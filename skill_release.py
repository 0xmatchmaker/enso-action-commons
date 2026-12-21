"""Create a reproducible download, or activate a verified version in a user-selected skill directory."""

import argparse
import hashlib
from pathlib import Path
import os
import tempfile
import zipfile
from io import BytesIO

from server import package
from commons import ROOT, VERSION


def build():
    folder = ROOT / "releases"
    folder.mkdir(exist_ok=True)
    path = folder / ("enso-watch-" + VERSION + ".zip")
    data = package()
    path.write_bytes(data)
    checksum = hashlib.sha256(data).hexdigest()
    path.with_suffix(".zip.sha256").write_text(checksum + "  " + path.name + "\n")
    return path


def activate(folder, archive, digest):
    data = archive.read_bytes()
    actual = hashlib.sha256(data).hexdigest()
    if actual != digest:
        raise ValueError("SHA-256 mismatch")
    folder.mkdir(exist_ok=True, parents=True)
    dest = folder / "enso-watch"
    versions = folder / ".enso-versions"
    versions.mkdir(exist_ok=True)
    if dest.exists() and not dest.is_symlink():
        raise ValueError("Existing unmanaged directory. Select a separate folder.")
    if dest.is_symlink() and not dest.resolve().is_relative_to(versions.resolve()):
        raise ValueError("Unmanaged link")
    slot = versions / actual
    with tempfile.TemporaryDirectory(dir=versions) as tmp:
        tmp = Path(tmp)
        with zipfile.ZipFile(BytesIO(data)) as z:
            if "enso-watch/SKILL.md" not in z.namelist():
                raise ValueError("Missing Skill")
            for name in z.namelist():
                if (
                    not name.startswith("enso-watch/")
                    or ".." in Path(name).parts
                    or "\\" in name
                ):
                    raise ValueError("Invalid path")
            z.extractall(tmp)
        if not slot.exists():
            (tmp / "enso-watch").rename(slot)
        link = tmp / "current"
        link.symlink_to(slot.resolve(), target_is_directory=True)
        os.replace(link, dest)
    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--install", type=Path)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--sha256")
    args = parser.parse_args()
    if args.install:
        if not args.archive or not args.sha256:
            parser.error("--archive and --sha256 are required")
        print(activate(args.install, args.archive, args.sha256))
    else:
        print(build())
