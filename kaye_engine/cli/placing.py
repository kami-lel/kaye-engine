"""
placing.py

define the placing helpers shared by the installer placers: a backup and
replace of one file, a folder swap through sibling temp names, the
verdict that reports what a swap would change, and a temp write that
renames into place; every helper logs through the logger its caller
passes, so each command keeps its own log lines and log level
"""

import logging
import os
import shutil
import uuid
from datetime import datetime
from pathlib import Path

from kaye_engine.badge import NEW_BADGE, OWR_BADGE, DEL_BADGE, UNDO_BADGE
from kaye_engine.cli.dry_run import is_dry_run
from kaye_engine.deed import track

__all__ = (
    "fail",
    "long_path",
    "replace_via_temp",
    "unique_backup",
    "place_file",
    "place_folder",
    "swap_in",
)


# Public API  ##################################################################
def fail(logger, message):
    """
    log ``message`` as critical, then exit 1

    :param logger: the caller's logger
    :param message: the reason, one line
    :type message: str
    :raises SystemExit: exit code 1
    """
    logger.critical(message)
    raise SystemExit(1)


def long_path(path):
    """
    :return: ``path`` as an extended-length path on Windows, so a deep
            tree passes MAX_PATH; unchanged elsewhere
    """
    if os.name != "nt":
        return path
    full = os.path.abspath(path)
    if full.startswith("\\\\?\\"):
        return full
    if full.startswith("\\\\"):
        return "\\\\?\\UNC\\" + full[2:]
    return "\\\\?\\" + full


def replace_via_temp(logger, path, data):
    """
    write ``data`` (bytes) to a sibling temp file, then rename it over
    ``path``; both steps are logged, and skipped under a dry run

    :param logger: the caller's logger
    :param path: the file to write
    :type path: Path
    :param data: the new content
    :type data: bytes
    """
    tmp = path.with_name("{}.tmp-{}".format(path.name, uuid.uuid4().hex[:8]))
    try:
        with track(logger).create_tmp(tmp):
            if not is_dry_run():
                tmp.write_bytes(data)
        with track(logger).mv_file(tmp, path) as moved:
            moved.level = logging.DEBUG
            if not is_dry_run():
                os.replace(tmp, path)
    except OSError as err:
        tmp.unlink(missing_ok=True)
        fail(logger, "could not write {}: {}".format(path, err))


def unique_backup(path):
    """
    :return: a ``NAME.STAMP.bak`` sibling of ``path`` that does not exist,
            numbered ``-2``, ``-3``, ... on a clash
    :rtype: Path
    """
    stamp = datetime.now().strftime("%Y%m%d%H%M%S")
    bak = path.with_name("{}.{}.bak".format(path.name, stamp))
    count = 1
    while bak.exists():
        count += 1
        bak = path.with_name("{}.{}-{}.bak".format(path.name, stamp, count))
    return bak


def place_file(logger, src, dest):
    """
    create ``dest`` from ``src``, or back up a differing ``dest`` and
    replace it; leave it when equal

    :param logger: the caller's logger
    :param src: the payload file
    :type src: Path
    :param dest: the installed file
    :type dest: Path
    """
    data = src.read_bytes()
    if not dest.exists():
        with track(logger).create_file(dest):
            replace_via_temp(logger, dest, data)
        return
    if dest.read_bytes() == data:
        logger.skip("unchanged " + str(dest))
        return

    bak = unique_backup(dest)
    with track(logger).cp_file(dest, bak):
        if not is_dry_run():
            shutil.copy2(dest, bak)
    with track(logger).owr_file(dest):
        replace_via_temp(logger, dest, data)


def place_folder(logger, src, dest, label="marketplace folder"):
    """
    make the installed folder ``dest`` equal ``src``; logs the file-level
    verdict first, and skips the swap when the trees already match

    :param logger: the caller's logger
    :param src: the payload folder
    :type src: Path
    :param dest: the installed folder, created or replaced
    :type dest: Path
    :param label: the folder's kind, named in the failure and undo lines
    :type label: str
    """
    added, changed, removed = diff_trees(src, dest)
    if dest.exists() and not (added or changed or removed):
        logger.skip("unchanged " + str(dest))
        return

    log_tree_diff(logger, dest.name, added, changed, removed)
    deed = track(logger).owr_file if dest.exists() else track(logger).create_dir
    with deed(dest):
        swap_in(logger, src, dest, label)


def swap_in(logger, src, dest, label="marketplace folder"):
    """
    copy ``src`` to a sibling temp folder, move any old ``dest`` aside,
    rename the copy into place, delete the old; on an error the old folder
    comes back and the temp folder goes; every step is logged, and skipped
    under a dry run

    :param logger: the caller's logger
    :param src: the payload folder
    :type src: Path
    :param dest: the installed folder
    :type dest: Path
    :param label: the folder's kind, named in the failure and undo lines
    :type label: str
    """
    token = uuid.uuid4().hex[:6]
    tmp = dest.with_name("{}.n-{}".format(dest.name, token))
    old = dest.with_name("{}.o-{}".format(dest.name, token))
    had_old = dest.exists()
    try:
        with track(logger).create_tmp(tmp):
            if not is_dry_run():
                shutil.copytree(long_path(src), long_path(tmp))
        if had_old:
            with track(logger).mv_file(dest, old) as aside:
                aside.level = logging.DEBUG
                if not is_dry_run():
                    os.replace(long_path(dest), long_path(old))
        try:
            with track(logger).mv_file(tmp, dest) as placed:
                placed.level = logging.DEBUG
                if not is_dry_run():
                    os.replace(long_path(tmp), long_path(dest))
        except OSError:
            if had_old and not is_dry_run() and old.exists():
                os.replace(long_path(old), long_path(dest))
                logger.caution(
                    "restore old {}: {} -> {}".format(label, old, dest),
                    badges=UNDO_BADGE,
                )
            raise
    except OSError as err:
        if not is_dry_run():
            shutil.rmtree(long_path(tmp), ignore_errors=True)
        fail(
            logger,
            "could not replace {}, is a file in it open in another "
            "program? {}".format(label, err),
        )
    if had_old:
        with track(logger).del_dir(old) as dropped:
            dropped.level = logging.DEBUG
            if not is_dry_run():
                try:
                    shutil.rmtree(long_path(old))
                except OSError as err:
                    # a handle held elsewhere: the swap stands, callers go on
                    logger.warning(
                        "could not delete {}, remove it later: {}".format(
                            old, err
                        )
                    )


# Auxiliaries  #################################################################
def tree_files(root):
    """
    :return: every file under ``root``, sorted, relative to ``root``
    :rtype: list[Path]
    """
    return sorted(p.relative_to(root) for p in root.rglob("*") if p.is_file())


def diff_trees(src, dest):
    """
    :return: files the swap adds, changes and removes, as three sorted lists
            of paths relative to the tree root; read-only
    :rtype: tuple[list[Path], list[Path], list[Path]]
    """
    new = tree_files(src)
    old = tree_files(dest) if dest.exists() else []
    added = [f for f in new if f not in old]
    removed = [f for f in old if f not in new]
    changed = [
        f for f in new
        if f in old and (src / f).read_bytes() != (dest / f).read_bytes()
    ]
    return added, changed, removed


def log_tree_diff(logger, name, added, changed, removed):
    """
    log one ``DEBUG`` line per file the swap touches, then a count line

    :param name: the folder name, for the count line
    :type name: str
    """
    for rel in added:
        logger.debug("add " + rel.as_posix(), badges=NEW_BADGE)
    for rel in changed:
        logger.debug("change " + rel.as_posix(), badges=OWR_BADGE)
    for rel in removed:
        logger.debug("remove " + rel.as_posix(), badges=DEL_BADGE)
    logger.debug(
        "{}: {} added, {} changed, {} removed".format(
            name, len(added), len(changed), len(removed)
        )
    )
