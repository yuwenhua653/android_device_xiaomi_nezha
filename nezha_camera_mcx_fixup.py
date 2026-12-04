#!/usr/bin/env python3
"""C1/C2: Port the stock307 MCX lookup fix to the exact stock407 blob, guarded by whole-file SHA-256.

Only odm/lib64/hw/com.qti.chi.override.so from stock407 is supported.
The shorter lookup pattern retains the dot boundary without changing the
string allocation or its terminating NUL. The loader still uses the complete
filename returned by the directory scan.

extract-utils integration (odm CHI only)::

    blob_fixup().call(mcx_fixup, need_tmp_dir=False)

The callback accepts extract-utils' ctx, file and file_path arguments and any
optional tmp_dir keyword. A rejected input raises an exception and stops
extraction. This module requires only the Python standard library.
"""

import argparse
import hashlib
import os
from pathlib import Path
import stat
import sys
import tempfile


ORIGINAL_SHA256 = "9709af32a456c49f09a23408e4db37a74c99cbf654c45780810f13829182bead"
PATCHED_SHA256 = "05c622c1d9598ffdfe829cd300695c49ec4871f348d5d47fab32b24b89fbf0c8"
EXPECTED_SIZE = 7902296
PATCH_OFFSET = 0xb7996
ORIGINAL_PATTERN = b"linearmapper"
PATCHED_PATTERN = b".linearmappe"


class FixupError(RuntimeError):
    """The target is unsupported or changed while the fixup was running."""


def _read_regular(path):
    """Refuse a final-component symlink; unrelated workspace links are valid."""
    before = path.lstat()
    if stat.S_ISLNK(before.st_mode):
        raise FixupError("refusing a symlink target: {}".format(path))
    if not stat.S_ISREG(before.st_mode):
        raise FixupError("target is not a regular file: {}".format(path))
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(str(path), flags)
    with os.fdopen(fd, "rb") as stream:
        current = os.fstat(stream.fileno())
        if not stat.S_ISREG(current.st_mode):
            raise FixupError("target is not a regular file: {}".format(path))
        if (before.st_dev, before.st_ino) != (current.st_dev, current.st_ino):
            raise FixupError("target changed while opening: {}".format(path))
        if current.st_size != EXPECTED_SIZE:
            raise FixupError("unsupported size {}: {}".format(current.st_size, path))
        data = stream.read(EXPECTED_SIZE + 1)
        after = os.fstat(stream.fileno())
    if len(data) != EXPECTED_SIZE or current.st_mtime_ns != after.st_mtime_ns:
        raise FixupError("target changed while reading: {}".format(path))
    return data, current


def patch_file(path, *, apply=False):
    """Check either accepted image, optionally patch the original atomically.

    A successful check accepts both states and reports which one is present;
    it does not imply that an original image has already been patched.
    Unknown hashes are always rejected, including other existing blob fixups.
    Returns a dict with state, changed, sha256_before and sha256_after.
    """
    path = Path(path).expanduser()
    data, metadata = _read_regular(path)
    digest = hashlib.sha256(data).hexdigest()
    if digest == ORIGINAL_SHA256:
        state, pattern = "original", ORIGINAL_PATTERN
    elif digest == PATCHED_SHA256:
        state, pattern = "patched", PATCHED_PATTERN
    else:
        raise FixupError("unsupported SHA-256 {}: {}".format(digest, path))

    end = PATCH_OFFSET + len(pattern)
    if data[PATCH_OFFSET:end + 1] != pattern + b"\0":
        raise FixupError("unexpected lookup bytes or NUL: {}".format(path))

    result = {
        "state": state,
        "changed": False,
        "sha256_before": digest,
        "sha256_after": digest,
    }
    if not apply or state == "patched":
        return result

    patched = data[:PATCH_OFFSET] + PATCHED_PATTERN + data[end:]
    if len(patched) != len(data) or hashlib.sha256(patched).hexdigest() != PATCHED_SHA256:
        raise FixupError("internal patch verification failed")

    fd, temporary = tempfile.mkstemp(prefix=".nezha-mcx-", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(patched)
            stream.flush()
            if hasattr(os, "fchmod"):
                os.fchmod(stream.fileno(), stat.S_IMODE(metadata.st_mode))
            else:
                os.chmod(temporary, stat.S_IMODE(metadata.st_mode))
            os.fsync(stream.fileno())
        # Do not replace a concurrently edited or newly symlinked blob.
        latest, latest_stat = _read_regular(path)
        if (latest_stat.st_dev, latest_stat.st_ino) != (metadata.st_dev, metadata.st_ino):
            raise FixupError("target replaced during fixup: {}".format(path))
        if latest != data or stat.S_IMODE(latest_stat.st_mode) != stat.S_IMODE(metadata.st_mode):
            raise FixupError("target changed during fixup: {}".format(path))
        os.replace(temporary, str(path))
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)

    result.update(state="patched", changed=True, sha256_after=PATCHED_SHA256)
    return result


def mcx_fixup(ctx, file, file_path, *args, **kwargs):
    """Callback for blob_fixup.call; extract-utils ignores the return value."""
    patch_file(file_path, apply=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="path to vendor com.qti.chi.override.so")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true", help="validate and report original/patched state")
    action.add_argument("--apply", action="store_true", help="apply once; already patched is a no-op")
    args = parser.parse_args(argv)
    try:
        result = patch_file(args.path, apply=args.apply)
    except (FixupError, OSError) as exc:
        print("error: {}".format(exc), file=sys.stderr)
        return 1
    change = "updated" if result["changed"] else "unchanged"
    print("{} ({}) {} SHA-256={}".format(result["state"], change, args.path, result["sha256_after"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
