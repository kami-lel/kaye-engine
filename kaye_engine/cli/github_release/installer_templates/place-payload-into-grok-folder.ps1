# place-payload-into-grok-folder.ps1: run by install-grok.cmd from src/, not by
# hand.
# Puts the Grok prompt and plugins into GROK_HOME, or %USERPROFILE%\.grok, and
# with -AgentsWindow the Agents Window plugins into %USERPROFILE%\.cursor.
# Follows the Grok Build section of docs/installer-algorithm-doc.md; the
# config.toml edit is that section's text scanner, held to the same golden
# vectors as the Python module and the Linux script.

param([switch]$AgentsWindow)

$ErrorActionPreference = 'Stop'

$Payload = Join-Path (Split-Path $PSScriptRoot -Parent) 'payload'
if ($env:GROK_HOME) {
    $Grok = [System.IO.Path]::GetFullPath($env:GROK_HOME)
} else {
    $Grok = [System.IO.Path]::GetFullPath((Join-Path $env:USERPROFILE '.grok'))
}
$Cursor = [System.IO.Path]::GetFullPath((Join-Path $env:USERPROFILE '.cursor'))
$Utf8 = New-Object System.Text.UTF8Encoding($false)
$Bom = [string][char]0xFEFF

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

# the plugin folder names under Root, each checked against its manifest
function Get-PluginNames([string]$Root, [string]$ManifestRel) {
    $names = @()
    if (Test-Path -LiteralPath $Root -PathType Container) {
        foreach ($dir in @(Get-ChildItem -LiteralPath $Root -Directory | Sort-Object Name)) {
            $manifest = Join-Path $dir.FullName $ManifestRel
            if (-not (Test-Path -LiteralPath $manifest -PathType Leaf)) {
                Fail "$($dir.FullName) has no $ManifestRel"
            }
            $data = Read-Json $manifest
            $nameProp = $data.PSObject.Properties['name']
            if ($null -eq $nameProp -or $nameProp.Value -cne $dir.Name) {
                Fail "$manifest name differs from its folder name"
            }
            if ($dir.Name -cnotmatch '^[A-Za-z0-9._-]+$') {
                Fail "plugin name $($dir.Name) has a character config.toml cannot hold"
            }
            $names += $dir.Name
        }
    }
    return ,$names
}

# copy a file: created, kept when equal, else backed up and replaced
function Place-File([string]$Src, [string]$Dest) {
    $base = Split-Path -Leaf $Dest
    if (-not (Test-Path -LiteralPath $Dest -PathType Leaf)) {
        Copy-Item -LiteralPath $Src -Destination $Dest
        Write-Host "${base}: created"
    } elseif (-not (Test-SameFile $Dest $Src)) {
        $stamp = Get-Date -Format 'yyyyMMddHHmmss'
        $bak = "$Dest.$stamp.bak"
        $count = 1
        while (Test-Path -LiteralPath $bak) {
            $count++
            $bak = "$Dest.$stamp-$count.bak"
        }
        Copy-Item -LiteralPath $Dest -Destination $bak
        $tmp = "$Dest.tmp-$(New-Token)"
        Copy-Item -LiteralPath $Src -Destination $tmp
        Move-Item -LiteralPath $tmp -Destination $Dest -Force
        Write-Host "${base}: replaced, backup $(Split-Path -Leaf $bak)"
    } else {
        Write-Host "${base}: unchanged"
    }
}

# make the plugin folder Dest equal Src: kept when equal, else swapped in
function Swap-Folder([string]$Src, [string]$Dest) {
    $base = Split-Path -Leaf $Dest
    if ((Test-Path -LiteralPath $Dest -PathType Container) -and (Test-SameTree $Src $Dest)) {
        Write-Host "${base}/: unchanged"
        return
    }
    $token = New-Token 6
    $tmp = "$Dest.n-$token"
    $old = "$Dest.o-$token"
    try {
        Copy-Item -LiteralPath (Get-LongPath $Src) -Destination (Get-LongPath $tmp) -Recurse
        if (Test-Path -LiteralPath (Get-LongPath $Dest)) {
            Move-Item -LiteralPath (Get-LongPath $Dest) -Destination (Get-LongPath $old)
        }
        try {
            Move-Item -LiteralPath (Get-LongPath $tmp) -Destination (Get-LongPath $Dest)
        } catch {
            if (Test-Path -LiteralPath (Get-LongPath $old)) {
                Move-Item -LiteralPath (Get-LongPath $old) -Destination (Get-LongPath $Dest)
            }
            throw
        }
    } catch {
        if (Test-Path -LiteralPath (Get-LongPath $tmp)) { Remove-Item -LiteralPath (Get-LongPath $tmp) -Recurse -Force }
        Fail "could not replace plugin folder, is a file in it open in another program? $($_.Exception.Message)"
    }
    if (Test-Path -LiteralPath (Get-LongPath $old)) {
        # a handle held elsewhere: the swap stands and the config step still runs
        try {
            Remove-Item -LiteralPath (Get-LongPath $old) -Recurse -Force -ErrorAction Stop
        } catch {
            Write-Host "warning: could not delete $base.o-$token, remove it later: $($_.Exception.Message)" -ForegroundColor Yellow
        }
    }
    Write-Host "${base}/: replaced"
}

# config.toml text scanner (Config Edit of the doc); the regexes are the
# Python module's, in multi-line mode
$HeaderRe = '(?m)^[ \t]*\[plugins\][ \t]*(?:#[^\r\n]*)?(?=\r?$)'
$AnyHeaderRe = '(?m)^[ \t]*\['
$OddRe = '(?m)^[ \t]*(?:\[\[[ \t]*plugins[ \t]*\]\]|plugins[ \t]*[.=])'
$EnabledRe = '(?m)^[ \t]*enabled[ \t]*=[ \t]*'
$EnabledDottedRe = '(?m)^[ \t]*enabled[ \t]*\.'
$DisabledRe = '(?m)^[ \t]*disabled[ \t]*=[ \t]*'
$CommentRe = '#[^\r\n]*'
$CompatHeaderRe = '(?m)^[ \t]*\[compat\.claude\][ \t]*(?:#[^\r\n]*)?(?=\r?$)'
$CompatOffRe = '(?m)^[ \t]*agents[ \t]*=[ \t]*false\b'

# first match of Pattern within [Start, End), as its index and end; $null if none
function Find-At([string]$Pattern, [string]$Text, [int]$Start, [int]$End) {
    $m = [regex]::Match($Text.Substring($Start, $End - $Start), $Pattern)
    if (-not $m.Success) { return $null }
    return [pscustomobject]@{ Index = $Start + $m.Index; End = $Start + $m.Index + $m.Length }
}

function ConvertTo-Quoted([string]$Name) { return '"' + $Name + '"' }

function Get-EnabledLine([string[]]$Names) {
    $items = @($Names | ForEach-Object { ConvertTo-Quoted $_ })
    return 'enabled = [' + ($items -join ', ') + ']'
}

function New-ConfigResult([string]$Text, [string]$Outcome, [string[]]$Added, [string[]]$Warned, [string[]]$Lines) {
    return [pscustomobject]@{ Text = $Text; Outcome = $Outcome; Added = $Added; Warned = $Warned; Lines = $Lines }
}

# a flat array of strings from the '[' at Start, or $null for another shape
function Read-StringArray([string]$Text, [int]$Start, [int]$Limit) {
    $names = @()
    $lastEnd = $null
    $i = $Start + 1
    while ($i -lt $Limit) {
        $c = $Text[$i]
        if ($c -eq ']') {
            return [pscustomobject]@{ Names = $names; Close = $i; LastEnd = $lastEnd }
        }
        if ($c -eq '"' -or $c -eq "'") {
            $end = $Text.IndexOf($c, $i + 1)
            if ($end -lt 0 -or $end -ge $Limit) { return $null }
            $inner = $Text.Substring($i + 1, $end - $i - 1)
            if ($inner.Contains('\') -or $inner.Contains("`n") -or $inner.Contains("`r")) { return $null }
            $names += $inner
            $lastEnd = $end + 1
            $i = $end + 1
            continue
        }
        if ($c -eq '#') {
            $nl = $Text.IndexOf("`n", $i)
            if ($nl -lt 0 -or $nl -ge $Limit) { return $null }
            $i = $nl
            continue
        }
        if (" `t`r`n,".IndexOf($c) -ge 0) { $i++; continue }
        return $null
    }
    return $null
}

# the names in the table's disabled array; $null for another shape
function Get-DisabledNames([string]$Text, [int]$RStart, [int]$REnd) {
    $m = Find-At $DisabledRe $Text $RStart $REnd
    if ($null -eq $m) { return ,@() }
    if ($m.End -ge $Text.Length -or $Text[$m.End] -ne '[') { return $null }
    $scan = Read-StringArray $Text $m.End $REnd
    if ($null -eq $scan) { return $null }
    return ,$scan.Names
}

# the text with the missing names added at the end of the enabled array
function Add-Names([string]$Text, [string[]]$Names, [string]$Eol, [int]$OpenAt, $Scan) {
    $close = $Scan.Close
    $lastEnd = $Scan.LastEnd
    $start = $OpenAt + 1
    $joined = (@($Names | ForEach-Object { ConvertTo-Quoted $_ })) -join ', '
    if (-not $Text.Substring($start, $close - $start).Contains("`n")) {
        $body = $Text.Substring($start, $close - $start)
        $stripped = $body.TrimEnd()
        $rest = $body.Substring($stripped.Length)
        if ($stripped.Trim().Length -eq 0) {
            $newBody = $joined
        } elseif ($stripped.EndsWith(',')) {
            $newBody = $stripped + ' ' + $joined + ',' + $rest
        } else {
            $newBody = $stripped + ', ' + $joined + $rest
        }
        return $Text.Substring(0, $start) + $newBody + $Text.Substring($close)
    }

    $lineStart = $Text.LastIndexOf("`n", $close - 1) + 1
    if ($Text.Substring($lineStart, $close - $lineStart).Trim(" `t").Length -gt 0) {
        return $null
    }
    $indent = '  '
    if ($null -ne $lastEnd) {
        $lastLine = $Text.LastIndexOf("`n", $lastEnd - 1) + 1
        $lead = $Text.Substring($lastLine, $lastEnd - $lastLine)
        $indent = $lead.Substring(0, $lead.Length - $lead.TrimStart(" `t").Length)
    }
    $newLines = -join @($Names | ForEach-Object { $indent + (ConvertTo-Quoted $_) + ',' + $Eol })
    $head = $Text.Substring(0, $lineStart)
    if ($null -ne $lastEnd) {
        $seg = [regex]::Replace($Text.Substring($lastEnd, $close - $lastEnd), $CommentRe, '')
        if (-not $seg.Contains(',')) {
            $head = $Text.Substring(0, $lastEnd) + ',' + $Text.Substring($lastEnd, $lineStart - $lastEnd)
        }
    }
    return $head + $newLines + $Text.Substring($lineStart)
}

# returns the ConfigResult of the edit; Outcome is edit, unchanged or manual
function Merge-ConfigText([string]$Text, [string[]]$Names) {
    $bom = ''
    if ($Text.StartsWith($Bom)) {
        $bom = $Bom
        $Text = $Text.Substring(1)
    }
    $eol = "`n"
    if ($Text.Contains("`r`n")) { $eol = "`r`n" }
    $manual = New-ConfigResult ($bom + $Text) 'manual' @() @() @('[plugins]', (Get-EnabledLine $Names))

    if ($Text.Trim().Length -eq 0) {
        $fresh = '[plugins]' + $eol + (Get-EnabledLine $Names) + $eol
        return New-ConfigResult ($bom + $fresh) 'edit' $Names @() @()
    }
    if ($null -ne (Find-At $OddRe $Text 0 $Text.Length)) { return $manual }

    $headers = @([regex]::Matches($Text, $HeaderRe))
    if ($headers.Count -gt 1) { return $manual }
    if ($headers.Count -eq 0) {
        $base = $Text
        if (-not $base.EndsWith($eol)) { $base += $eol }
        $base += $eol + '[plugins]' + $eol + (Get-EnabledLine $Names) + $eol
        return New-ConfigResult ($bom + $base) 'edit' $Names @() @()
    }

    $rStart = $headers[0].Index + $headers[0].Length
    $next = Find-At $AnyHeaderRe $Text $rStart $Text.Length
    $rEnd = if ($null -ne $next) { $next.Index } else { $Text.Length }
    if ($null -ne (Find-At $EnabledDottedRe $Text $rStart $rEnd)) { return $manual }
    $off = Get-DisabledNames $Text $rStart $rEnd
    if ($null -eq $off) { return $manual }

    $enabled = Find-At $EnabledRe $Text $rStart $rEnd
    if ($null -eq $enabled) {
        $todo = @($Names | Where-Object { $_ -notin $off })
        $warned = @($Names | Where-Object { $_ -in $off })
        $out = $Text.Substring(0, $rStart) + $eol + (Get-EnabledLine $todo) + $Text.Substring($rStart)
        return New-ConfigResult ($bom + $out) 'edit' $todo $warned @()
    }
    if ($enabled.End -ge $Text.Length -or $Text[$enabled.End] -ne '[') { return $manual }
    $scan = Read-StringArray $Text $enabled.End $rEnd
    if ($null -eq $scan) { return $manual }

    $missing = @($Names | Where-Object { $_ -notin $scan.Names })
    $warned = @($missing | Where-Object { $_ -in $off })
    $todo = @($missing | Where-Object { $_ -notin $off })
    if ($todo.Count -eq 0) {
        return New-ConfigResult ($bom + $Text) 'unchanged' @() $warned @()
    }
    $out = Add-Names $Text $todo $eol $enabled.End $scan
    if ($null -eq $out) { return $manual }
    return New-ConfigResult ($bom + $out) 'edit' $todo $warned @()
}

function Read-ConfigText([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { return '' }
    try {
        $strict = New-Object System.Text.UTF8Encoding($false, $true)
        return $strict.GetString([System.IO.File]::ReadAllBytes($Path))
    } catch {
        Fail "$Path is not readable: $($_.Exception.Message)"
    }
}

function Test-CompatAgentsOff([string]$Text) {
    $head = Find-At $CompatHeaderRe $Text 0 $Text.Length
    if ($null -eq $head) { return $false }
    $next = Find-At $AnyHeaderRe $Text $head.End $Text.Length
    $end = if ($null -ne $next) { $next.Index } else { $Text.Length }
    return ($null -ne (Find-At $CompatOffRe $Text $head.End $end))
}

try {
    # 0 locate
    $terminal = Join-Path $Payload 'plugins'
    $window = Join-Path $Payload 'window'

    # 1 preflight: no write before every check passes
    $newPrompt = Join-Path $Payload 'AGENTS.md'
    if (-not (Test-Path -LiteralPath $newPrompt -PathType Leaf)) {
        Fail 'payload has no AGENTS.md'
    }
    $names = Get-PluginNames $terminal '.grok-plugin\plugin.json'
    if ($names.Count -eq 0) { Fail 'payload lists no terminal plugin' }
    $windowNames = @()
    if ($AgentsWindow) {
        if (-not (Test-Path -LiteralPath (Join-Path $window 'user-rules.md') -PathType Leaf)) {
            Fail 'payload has no window\user-rules.md'
        }
        $windowNames = Get-PluginNames (Join-Path $window 'plugins') '.cursor-plugin\plugin.json'
        if ($windowNames.Count -eq 0) { Fail 'payload lists no Agents Window plugin' }
    }
    $configPath = Join-Path $Grok 'config.toml'
    $configText = Read-ConfigText $configPath
    $config = Merge-ConfigText $configText $names

    if (-not (Test-Path -LiteralPath $Grok -PathType Container)) {
        New-Item -ItemType Directory -Path $Grok | Out-Null
    }

    # 2 AGENTS.md
    Place-File $newPrompt (Join-Path $Grok 'AGENTS.md')

    # 3 each plugin folder
    $pluginsDir = Join-Path $Grok 'plugins'
    if (-not (Test-Path -LiteralPath $pluginsDir -PathType Container)) {
        New-Item -ItemType Directory -Path $pluginsDir | Out-Null
    }
    foreach ($name in $names) {
        Swap-Folder (Join-Path $terminal $name) (Join-Path $pluginsDir $name)
    }

    # 4 config.toml: text edit, see Config Edit
    foreach ($name in $config.Warned) {
        Write-Host "warning: config.toml: $name left off, listed in disabled" -ForegroundColor Yellow
    }
    if ($config.Outcome -eq 'manual') {
        Write-Host 'warning: config.toml: a shape the edit does not touch, add by hand:' -ForegroundColor Yellow
        foreach ($line in $config.Lines) { Write-Host "    $line" -ForegroundColor Yellow }
    } elseif ($config.Outcome -eq 'unchanged') {
        Write-Host 'config.toml: unchanged'
    } else {
        foreach ($name in $config.Added) { Write-Host "config.toml: enable $name" }
        $tmp = "$configPath.tmp-$(New-Token)"
        [System.IO.File]::WriteAllBytes($tmp, $Utf8.GetBytes($config.Text))
        Move-Item -LiteralPath $tmp -Destination $configPath -Force
    }

    # 5 Agents Window half, only with -AgentsWindow
    if ($AgentsWindow) {
        $localDir = Join-Path $Cursor 'plugins\local'
        if (-not (Test-Path -LiteralPath $localDir -PathType Container)) {
            New-Item -ItemType Directory -Path $localDir | Out-Null
        }
        foreach ($name in $windowNames) {
            Swap-Folder (Join-Path $window "plugins\$name") (Join-Path $localDir $name)
        }
        Place-File (Join-Path $window 'user-rules.md') (Join-Path $Grok 'kaye-user-rules.md')
        Write-Host 'paste kaye-user-rules.md into Customize, Rules in the Agents Window'
    }

    # 6 clash with %USERPROFILE%\.claude\CLAUDE.md
    $claudeMd = Join-Path $env:USERPROFILE '.claude\CLAUDE.md'
    $finalText = $configText
    if ($config.Outcome -eq 'edit') { $finalText = $config.Text }
    if ((Test-Path -LiteralPath $claudeMd -PathType Leaf) -and -not (Test-CompatAgentsOff $finalText)) {
        Write-Host "warning: Grok also loads $claudeMd: add these 2 lines to $configPath" -ForegroundColor Yellow
        Write-Host '    [compat.claude]' -ForegroundColor Yellow
        Write-Host '    agents = false' -ForegroundColor Yellow
    }
} catch {
    Fail $_.Exception.Message
}
