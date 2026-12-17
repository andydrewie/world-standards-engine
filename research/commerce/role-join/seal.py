"""Verify the frozen design, exact authored packets and independent calculations."""
from collections import Counter

from cases import encode, digest, panel
from snapshot import DESIGN, HERE, ORIGINAL, PROTOCOL, hash_bytes, load, source
from worksheet import register


def design():
    seen, hashes, packets, manifest = {}, set(), [], []
    with load(ORIGINAL):
        for name, obj, key, pair in panel():
            stamp = digest(obj)
            if stamp in hashes or name in seen:
                raise ValueError("duplicate", name)
            hashes.add(stamp)
            if pair and seen[pair] != key:
                raise ValueError("inconsistent pair", pair)
            seen[name] = key
            result = register(obj)
            if result != key:
                raise ValueError("worksheet disagreement", name, result, key)
            manifest.append(dict(name=name, packetSha256=stamp, key=key, pairedWith=pair,
                                 withoutJoin=register(obj, join=False)))
            packets.append(obj)
    frozen = dict(reference=ORIGINAL, protocol=DESIGN, protocolSha256=hash_bytes(source(DESIGN, PROTOCOL)),
                  files={f: hash_bytes((HERE / f).read_bytes()) for f in
                         ("cases.py", "worksheet.py", "snapshot.py", "seal.py", "plan.md")},
                  manifest=manifest)
    return encode(frozen) + b"\n", packets, manifest


def checked():
    data, packets, manifest = design()
    if data != (HERE / "lock.json").read_bytes():
        raise ValueError("design, register, keys or generated packets changed")
    return packets, manifest


if __name__ == "__main__":
    data, packets, rows = design()
    path = HERE / "lock.json"
    if not path.exists():
        with path.open("xb") as fp:
            fp.write(data)
    if data != path.read_bytes():
        raise ValueError("changed lock")
    print("SHA-256", hash_bytes(data), "packets", len(rows))
    for axis in ("role", "principal"):
        print(axis, dict(Counter(row["key"][axis] for row in rows)))
