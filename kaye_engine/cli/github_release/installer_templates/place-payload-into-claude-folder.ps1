# place-payload-into-claude-folder.ps1: run by install.cmd from src/, not by
# hand.
# Puts the Claude Code prompt structure into %USERPROFILE%\.claude and
# enables its plugins in VS Code. Follows docs/installer-algorithm-doc.md
# (Claude VS Code Plugin); takes no argument and reads no setting.

$ErrorActionPreference = 'Stop'

$Payload = Join-Path (Split-Path $PSScriptRoot -Parent) 'payload'
$Claude = [System.IO.Path]::GetFullPath((Join-Path $env:USERPROFILE '.claude'))
$Utf8 = New-Object System.Text.UTF8Encoding($false)

function Fail([string]$Message) {
    Write-Host "ERROR: $Message" -ForegroundColor Red
    exit 1
}

function Read-Json([string]$Path) {
    try {
        $text = [System.IO.File]::ReadAllText($Path, $Utf8)
        $value = ConvertFrom-Json -InputObject $text
    } catch {
        Fail "$Path is not valid JSON: $($_.Exception.Message)"
    }
    return $value
}

# extended-length form of a path, so a deep tree passes MAX_PATH
function Get-LongPath([string]$P) {
    $full = [System.IO.Path]::GetFullPath($P)
    if ($full.StartsWith('\\?\')) { return $full }
    if ($full.StartsWith('\\')) { return '\\?\UNC\' + $full.Substring(2) }
    return '\\?\' + $full
}

function Get-RelativeFiles([string]$Root) {
    $long = (Get-LongPath $Root).TrimEnd('\')
    return @(Get-ChildItem -LiteralPath $long -Recurse -File -Force |
        ForEach-Object { $_.FullName.Substring($long.Length + 1) } |
        Sort-Object)
}

function Test-SameTree([string]$A, [string]$B) {
    $filesA = Get-RelativeFiles $A
    $filesB = Get-RelativeFiles $B
    if (($filesA -join "`n") -ne ($filesB -join "`n")) { return $false }
    foreach ($file in $filesA) {
        $hashA = (Get-FileHash -LiteralPath (Get-LongPath (Join-Path $A $file)) -Algorithm SHA256).Hash
        $hashB = (Get-FileHash -LiteralPath (Get-LongPath (Join-Path $B $file)) -Algorithm SHA256).Hash
        if ($hashA -ne $hashB) { return $false }
    }
    return $true
}

function Test-SameFile([string]$A, [string]$B) {
    return (Get-FileHash -LiteralPath $A -Algorithm SHA256).Hash -eq
        (Get-FileHash -LiteralPath $B -Algorithm SHA256).Hash
}

function New-Token([int]$Length = 8) {
    return [guid]::NewGuid().ToString('N').Substring(0, $Length)
}

# settings.json text merge (docs/installer-algorithm-doc.md, Settings Merge)
# JavaScriptSerializer only validates: it keeps keys that differ by case
# and empty keys, which ConvertFrom-Json of Windows PowerShell 5.1 rejects.
# The file itself is never re-serialized: spans are inserted or replaced.
Add-Type -AssemblyName System.Web.Extensions
$Ser = New-Object System.Web.Script.Serialization.JavaScriptSerializer
$Ser.MaxJsonLength = [int]::MaxValue
$Ws = " `t`r`n"
$MarketsKey = 'extraKnownMarketplaces'
$PluginsKey = 'enabledPlugins'

function Get-DictValue($Dict, [string]$Key) {
    if ($Dict -is [System.Collections.IDictionary] -and $Dict.ContainsKey($Key)) {
        return $Dict[$Key]
    }
    return $null
}

function Skip-Ws([string]$Text, [int]$I) {
    while ($I -lt $Text.Length -and $Ws.IndexOf($Text[$I]) -ge 0) { $I++ }
    return $I
}

function Get-StringEnd([string]$Text, [int]$I) {
    if ($Text[$I] -ne '"') { Fail 'settings.json is not valid JSON: unexpected quote style' }
    $I++
    while ($Text[$I] -ne '"') {
        if ($Text[$I] -eq '\') { $I += 2 } else { $I++ }
    }
    return $I + 1
}

function Get-ValueEnd([string]$Text, [int]$I) {
    $c = $Text[$I]
    if ($c -eq '"') { return (Get-StringEnd $Text $I) }
    if ($c -eq "'") { Fail 'settings.json is not valid JSON: unexpected quote style' }
    if ($c -eq '{' -or $c -eq '[') {
        $depth = 0
        while ($true) {
            $c = $Text[$I]
            if ($c -eq '"') { $I = Get-StringEnd $Text $I; continue }
            if ($c -eq '{' -or $c -eq '[') { $depth++ }
            elseif ($c -eq '}' -or $c -eq ']') { $depth-- }
            $I++
            if ($depth -eq 0) { return $I }
        }
    }
    while ($I -lt $Text.Length -and (',}]' + $Ws).IndexOf($Text[$I]) -lt 0) { $I++ }
    return $I
}

function Get-Members([string]$Text, [int]$Start) {
    $members = @()
    $i = $Start + 1
    while ($true) {
        $wsStart = $i
        $i = Skip-Ws $Text $i
        if ($Text[$i] -eq '}') {
            return [pscustomobject]@{ Members = $members; Close = $i }
        }
        $keyEnd = Get-StringEnd $Text $i
        $key = $Ser.DeserializeObject($Text.Substring($i, $keyEnd - $i))
        $valueStart = Skip-Ws $Text ((Skip-Ws $Text $keyEnd) + 1)
        $valueEnd = Get-ValueEnd $Text $valueStart
        $members += [pscustomobject]@{
            Key = [string]$key; WsStart = $wsStart; KeyStart = $i
            ValueStart = $valueStart; ValueEnd = $valueEnd
        }
        $i = Skip-Ws $Text $valueEnd
        if ($Text[$i] -eq ',') { $i++ }
    }
}

# the last of equal keys wins, as in a JSON parse; $null when absent
function Find-Member([string]$Text, [string[]]$Keys) {
    $start = Skip-Ws $Text 0
    $member = $null
    foreach ($key in $Keys) {
        if ($null -ne $member) { $start = $member.ValueStart }
        $found = @((Get-Members $Text $start).Members | Where-Object { $_.Key -ceq $key })
        if ($found.Count -eq 0) { return $null }
        $member = $found[-1]
    }
    return $member
}

function Get-Eol([string]$Text) {
    if ($Text.Contains("`r`n")) { return "`r`n" }
    return "`n"
}

function Get-Unit([string]$Text) {
    $members = @((Get-Members $Text (Skip-Ws $Text 0)).Members)
    if ($members.Count -gt 0) {
        $gap = $Text.Substring($members[0].WsStart, $members[0].KeyStart - $members[0].WsStart)
        $nl = $gap.LastIndexOf("`n")
        if ($nl -ge 0 -and $nl + 1 -lt $gap.Length) { return $gap.Substring($nl + 1) }
    }
    return '  '
}

function Get-LineIndent([string]$Text, [int]$Pos) {
    $s = $Pos
    while ($s -gt 0 -and $Text[$s - 1] -ne "`n") { $s-- }
    $e = $s
    while ($e -lt $Text.Length -and ($Text[$e] -eq ' ' -or $Text[$e] -eq "`t")) { $e++ }
    return $Text.Substring($s, $e - $s)
}

function ConvertTo-JsonLiteral([string]$S) {
    $sb = New-Object System.Text.StringBuilder
    [void]$sb.Append('"')
    foreach ($c in $S.ToCharArray()) {
        switch ([int]$c) {
            34 { [void]$sb.Append('\"') }
            92 { [void]$sb.Append('\\') }
            10 { [void]$sb.Append('\n') }
            13 { [void]$sb.Append('\r') }
            9 { [void]$sb.Append('\t') }
            8 { [void]$sb.Append('\b') }
            12 { [void]$sb.Append('\f') }
            default {
                if ([int]$c -lt 32) { [void]$sb.Append(('\u{0:x4}' -f [int]$c)) }
                else { [void]$sb.Append($c) }
            }
        }
    }
    [void]$sb.Append('"')
    return $sb.ToString()
}

function New-JsonObject($Items) { return [pscustomobject]@{ Items = @($Items) } }
function New-Pair($K, $V) { return [pscustomobject]@{ K = $K; V = $V } }

# a value is $true, a string, or a JsonObject
function Format-Value($Value, [string]$Indent, [string]$Unit, [string]$Eol, [bool]$Compact) {
    if ($Value -is [bool]) { return 'true' }
    if ($Value -is [string]) { return (ConvertTo-JsonLiteral $Value) }
    $items = @($Value.Items)
    if ($Compact) {
        $parts = @(foreach ($it in $items) {
            (ConvertTo-JsonLiteral $it.K) + ': ' + (Format-Value $it.V $Indent $Unit $Eol $true)
        })
        return '{' + ($parts -join ', ') + '}'
    }
    if ($items.Count -eq 0) { return '{}' }
    $inner = $Indent + $Unit
    $parts = @(foreach ($it in $items) {
        $inner + (ConvertTo-JsonLiteral $it.K) + ': ' + (Format-Value $it.V $inner $Unit $Eol $false)
    })
    return '{' + $Eol + ($parts -join (',' + $Eol)) + $Eol + $Indent + '}'
}

# insert Key: Value as the last member of the object at ParentKeys (the
# root when empty), copying the layout of its previous member
function Add-MemberText([string]$Text, [string[]]$ParentKeys, [string]$Key, $Value) {
    $unit = Get-Unit $Text
    $eol = Get-Eol $Text
    $parent = $null
    if ($ParentKeys.Count -gt 0) {
        $parent = Find-Member $Text $ParentKeys
        $start = $parent.ValueStart
    } else {
        $start = Skip-Ws $Text 0
    }
    $info = Get-Members $Text $start
    $members = @($info.Members)
    $keyText = (ConvertTo-JsonLiteral $Key) + ': '
    if ($members.Count -gt 0) {
        $last = $members[-1]
        $gap = $Text.Substring($last.WsStart, $last.KeyStart - $last.WsStart)
        $compact = -not $gap.Contains("`n")
        $indent = ''
        if (-not $compact) { $indent = $gap.Substring($gap.LastIndexOf("`n") + 1) }
        $member = $keyText + (Format-Value $Value $indent $unit $eol $compact)
        return $Text.Substring(0, $last.ValueEnd) + ',' + $gap + $member + $Text.Substring($last.ValueEnd)
    }
    if (-not $Text.Contains("`n")) {
        $member = $keyText + (Format-Value $Value '' $unit $eol $true)
        return $Text.Substring(0, $start) + '{' + $member + '}' + $Text.Substring($info.Close + 1)
    }
    $outer = ''
    if ($null -ne $parent) { $outer = Get-LineIndent $Text $parent.KeyStart }
    $inner = $outer + $unit
    $member = $keyText + (Format-Value $Value $inner $unit $eol $false)
    return $Text.Substring(0, $start) + '{' + $eol + $inner + $member + $eol + $outer + '}' + $Text.Substring($info.Close + 1)
}

function Confirm-Container([string]$Text, [string]$Key) {
    if ($null -eq (Find-Member $Text @($Key))) {
        $Text = Add-MemberText $Text @() $Key (New-JsonObject @())
    }
    return $Text
}

# returns @{ Text; Added; Kept; Present }
function Merge-SettingsText([string]$Text, [string]$Name, [string[]]$PluginNames, [string]$Path) {
    if ($Text.Trim().Length -eq 0) { $Text = "{}`n" }
    $added = @()
    $present = @()
    $kept = $false

    $Text = Confirm-Container $Text $MarketsKey
    $source = New-JsonObject @((New-Pair 'source' 'directory'), (New-Pair 'path' $Path))
    $entry = New-JsonObject @((New-Pair 'source' $source))
    $existing = Find-Member $Text @($MarketsKey, $Name)
    if ($null -eq $existing) {
        $Text = Add-MemberText $Text @($MarketsKey) $Name $entry
        $added += "marketplace $Name"
    } else {
        $found = $Ser.DeserializeObject($Text.Substring($existing.ValueStart, $existing.ValueEnd - $existing.ValueStart))
        $src = Get-DictValue $found 'source'
        $oldPath = Get-DictValue $src 'path'
        $isDirectory = ($src -is [System.Collections.IDictionary]) -and
            ((Get-DictValue $src 'source') -ceq 'directory') -and
            ($oldPath -is [string])
        if (-not $isDirectory) {
            $kept = $true
        } elseif ($oldPath -cne $Path) {
            $target = Find-Member $Text @($MarketsKey, $Name, 'source', 'path')
            $Text = $Text.Substring(0, $target.ValueStart) + (ConvertTo-JsonLiteral $Path) + $Text.Substring($target.ValueEnd)
            $added += "marketplace $Name path"
        }
    }

    $Text = Confirm-Container $Text $PluginsKey
    foreach ($plugin in $PluginNames) {
        $key = "$plugin@$Name"
        if ($null -eq (Find-Member $Text @($PluginsKey, $key))) {
            $Text = Add-MemberText $Text @($PluginsKey) $key $true
            $added += $key
        } else {
            $present += $key
        }
    }
    return [pscustomobject]@{ Text = $Text; Added = $added; Kept = $kept; Present = $present }
}

# the file's text without BOM, whether it had one; fails on invalid input
function Read-SettingsText([string]$Path) {
    $strict = New-Object System.Text.UTF8Encoding($false, $true)
    try {
        $bytes = [System.IO.File]::ReadAllBytes($Path)
        $skip = 0
        if ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF) { $skip = 3 }
        $text = $strict.GetString($bytes, $skip, $bytes.Length - $skip)
        if ($text.Trim().Length -gt 0) { $settings = $Ser.DeserializeObject($text) }
    } catch {
        $message = $_.Exception.Message
        if ($null -ne $_.Exception.InnerException) { $message = $_.Exception.InnerException.Message }
        Fail "$Path is not valid JSON: $message"
    }
    if ($text.Trim().Length -gt 0) {
        $badType = $settings -isnot [System.Collections.IDictionary]
        if (-not $badType) {
            foreach ($key in @($MarketsKey, $PluginsKey)) {
                if ($settings.ContainsKey($key) -and $settings[$key] -isnot [System.Collections.IDictionary]) { $badType = $true }
            }
        }
        if ($badType) { Fail 'settings.json has a key of the wrong type' }
    }
    return [pscustomobject]@{ Text = $text; Bom = ($skip -eq 3) }
}

try {
    # 0 locate
    $folders = @()
    if (Test-Path -LiteralPath $Payload -PathType Container) {
        $folders = @(Get-ChildItem -LiteralPath $Payload -Directory |
            Where-Object {
                Test-Path -LiteralPath (Join-Path $_.FullName '.claude-plugin\marketplace.json') -PathType Leaf
            })
    }
    if ($folders.Count -ne 1) {
        Fail 'expected exactly 1 marketplace folder in payload'
    }
    $M = $folders[0].Name  # marketplace folder name

    # 1 preflight: no write before every check passes
    $newPrompt = Join-Path $Payload 'CLAUDE.md'
    if (-not (Test-Path -LiteralPath $newPrompt -PathType Leaf)) {
        Fail 'payload has no CLAUDE.md'
    }
    $manifest = Read-Json (Join-Path $folders[0].FullName '.claude-plugin\marketplace.json')
    $nameProp = $manifest.PSObject.Properties['name']
    $pluginsProp = $manifest.PSObject.Properties['plugins']
    if ($null -eq $nameProp -or $nameProp.Value -isnot [string] -or $null -eq $pluginsProp) {
        Fail 'marketplace.json lacks a name or a plugins list'
    }
    $Name = $nameProp.Value  # marketplace name, keys settings.json
    if ($Name -ne $M) { Fail 'marketplace name differs from its folder name' }
    $Plugins = @()
    foreach ($plugin in @($pluginsProp.Value)) {
        $p = $null
        if ($plugin -is [pscustomobject]) { $p = $plugin.PSObject.Properties['name'] }
        if ($null -eq $p -or $p.Value -isnot [string] -or $p.Value -eq '') {
            Fail 'marketplace lists no plugin, or one has no name'
        }
        $Plugins += $p.Value
    }
    if ($Plugins.Count -eq 0) { Fail 'marketplace lists no plugin, or one has no name' }

    $settingsPath = Join-Path $Claude 'settings.json'
    $settingsText = ''
    $settingsBom = $false
    if (Test-Path -LiteralPath $settingsPath -PathType Leaf) {
        $read = Read-SettingsText $settingsPath
        $settingsText = $read.Text
        $settingsBom = $read.Bom
    }

    if (-not (Test-Path -LiteralPath $Claude -PathType Container)) {
        New-Item -ItemType Directory -Path $Claude | Out-Null
    }

    # 2 CLAUDE.md
    $oldPrompt = Join-Path $Claude 'CLAUDE.md'
    if (-not (Test-Path -LiteralPath $oldPrompt -PathType Leaf)) {
        Copy-Item -LiteralPath $newPrompt -Destination $oldPrompt
        Write-Host 'CLAUDE.md: created'
    } elseif (-not (Test-SameFile $oldPrompt $newPrompt)) {
        $stamp = Get-Date -Format 'yyyyMMddHHmmss'
        $bak = Join-Path $Claude "CLAUDE.md.$stamp.bak"
        $count = 1
        while (Test-Path -LiteralPath $bak) {
            $count++
            $bak = Join-Path $Claude "CLAUDE.md.$stamp-$count.bak"
        }
        Copy-Item -LiteralPath $oldPrompt -Destination $bak
        $tmp = Join-Path $Claude "CLAUDE.md.tmp-$(New-Token)"
        Copy-Item -LiteralPath $newPrompt -Destination $tmp
        Move-Item -LiteralPath $tmp -Destination $oldPrompt -Force
        Write-Host "CLAUDE.md: replaced, backup $(Split-Path -Leaf $bak)"
    } else {
        Write-Host 'CLAUDE.md: unchanged'
    }

    # 3 marketplace swap
    $src = $folders[0].FullName
    $dest = Join-Path $Claude $M
    if ((Test-Path -LiteralPath $dest -PathType Container) -and (Test-SameTree $src $dest)) {
        Write-Host "$M/: unchanged"
    } else {
        $token = New-Token 6
        $tmp = Join-Path $Claude "$M.n-$token"
        $old = Join-Path $Claude "$M.o-$token"
        try {
            Copy-Item -LiteralPath (Get-LongPath $src) -Destination (Get-LongPath $tmp) -Recurse
            if (Test-Path -LiteralPath (Get-LongPath $dest)) {
                Move-Item -LiteralPath (Get-LongPath $dest) -Destination (Get-LongPath $old)
            }
            try {
                Move-Item -LiteralPath (Get-LongPath $tmp) -Destination (Get-LongPath $dest)
            } catch {
                if (Test-Path -LiteralPath (Get-LongPath $old)) {
                    Move-Item -LiteralPath (Get-LongPath $old) -Destination (Get-LongPath $dest)
                }
                throw
            }
        } catch {
            if (Test-Path -LiteralPath (Get-LongPath $tmp)) { Remove-Item -LiteralPath (Get-LongPath $tmp) -Recurse -Force }
            Fail "could not replace marketplace folder, is a file in it open in another program? $($_.Exception.Message)"
        }
        if (Test-Path -LiteralPath (Get-LongPath $old)) {
            # a handle held elsewhere: the swap stands and step 4 still runs
            try {
                Remove-Item -LiteralPath (Get-LongPath $old) -Recurse -Force -ErrorAction Stop
            } catch {
                Write-Host "warning: could not delete $M.o-$token, remove it later: $($_.Exception.Message)" -ForegroundColor Yellow
            }
        }
        Write-Host "$M/: replaced"
    }

    # 4 settings.json: text edit, see Settings Merge
    try {
        $result = Merge-SettingsText $settingsText $Name $Plugins $dest
        if ($result.Kept) { Write-Host "settings.json: kept existing marketplace $Name" }
        if ($result.Added.Count -gt 0) {
            $check = $Ser.DeserializeObject($result.Text)
            $enabledCheck = Get-DictValue $check $PluginsKey
            foreach ($plugin in $Plugins) {
                if ($null -eq $enabledCheck -or -not $enabledCheck.ContainsKey("$plugin@$Name")) {
                    throw 'settings.json merge produced a wrong result, nothing written'
                }
            }
            $bytes = (New-Object System.Text.UTF8Encoding($false)).GetBytes($result.Text)
            if ($settingsBom) { $bytes = [byte[]]@(0xEF, 0xBB, 0xBF) + $bytes }
            $tmp = Join-Path $Claude "settings.json.tmp-$(New-Token)"
            [System.IO.File]::WriteAllBytes($tmp, $bytes)
            Move-Item -LiteralPath $tmp -Destination $settingsPath -Force
            Write-Host ('settings.json: added ' + ($result.Added -join ', '))
        } else {
            Write-Host 'settings.json: unchanged'
        }
    } catch {
        Fail "settings.json not updated: CLAUDE.md and $M are placed, a rerun is safe: $($_.Exception.Message)"
    }

    # 5 done
    Write-Host 'restart VS Code'
} catch {
    Fail $_.Exception.Message
}
