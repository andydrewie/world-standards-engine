"""Pack a freshly built public site for review. This command never deploys it."""

import argparse
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo

from operations.review_site import MANIFEST, verify
from wse.records import digest


def archive(site, output):
    manifest = verify(site)
    paths = {**manifest["files"], MANIFEST: digest((site / MANIFEST).read_bytes())}
    if output.resolve().is_relative_to(site.resolve()):
        raise ValueError("Keep the archive outside the public tree")
    with ZipFile(output, "x") as packed:
        for name, expected in sorted(paths.items()):
            path = site / name
            if path.is_symlink() or not path.resolve().is_relative_to(site.resolve()):
                raise ValueError("Unexpected path in public build")
            data = path.read_bytes()
            if digest(data) != expected:
                raise ValueError("Public build changed during packaging")
            info = ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            packed.writestr(info, data, compress_type=ZIP_STORED)
    with ZipFile(output) as packed:
        if {n: digest(packed.read(n)) for n in packed.namelist()} != paths:
            raise ValueError("Review archive readback failed")
    return digest(output.read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    print(archive(args.site, args.output), args.output.name)
