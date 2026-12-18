"""Offline verification of public background passages, no download or redistribution.

Use --raw DIRECTORY with the retained files named now30 and ftrfaq. Requires
pdftotext with -layout for the optional Census extract hash. The eCFR P indices
are zero-based within each XML section. Join descendants in order, concatenate
the specified paragraphs and remove Unicode whitespace before SHA-256.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import subprocess
from xml.etree import ElementTree


FILES = {
    "now30": ("https://www.ecfr.gov/api/versioner/v1/full/2026-12-15/title-15.xml?part=30",
              "2026-12-17T15:56:52Z", "15893e290ed142973a727f65cb7a30a9745f8e216c82044d041e423cff12bd60"),
    "ftrfaq": ("https://www.census.gov/foreign-trade/regulations/ftrfaqs.pdf",
               "2026-12-17T16:13:56Z", "a4fa1c5230a225c325061d0c2acefb5bbd8cb201d949f4af1ea8612a13ea92a8"),
}
PINS = {
    "filing": ("30.1", [85, 112], "2b81218ea00164cce833ae357dd2122ced962c8ca2eead5782d54a79af43243e"),
    "split_definition": ("30.1", [123, 128], "8e171a4d4c20f3cd40d939c5ec93ffdcf58b34df20c370947997433bff6950e9"),
    "timing": ("30.4", [13, 15, 16, 17], "3197af9ec48e06a4c73adde0dc506cb3d7501e47f6b3fdb134cd99f86b6ad891"),
    "quantities": ("30.6", [27, 28], "b7279122986f98a10655d33cb4543feabe31333196ffc865389e9ceaf4b6e855"),
    "delivered": ("30.6", range(30, 37), "7135020372e5af9afb4220f28acae07e0c851b113e0d83c8af9b1ba2fef59894"),
    "source_reference": ("30.6", [44], "6cf724799c350d97093012d28104783f135bba280d26997cba60037dd483dfa0"),
    "license_field": ("30.6", [81], "59f0302dcb5494fecd8067587341deb87fd1f5a0a97d4c400b761d6f6f3bb0d0"),
    "carrier_split": ("30.28", [0, 1, 2], "b3022b7c18f5f48d1b390b8a6a4eda03e06ac970cd5c21c35fcf2dfbbd0da3ab"),
}
FAQ = "3fcca88ad24c7fb0c8fb58ac15c13a2928975186476c5615e7540e397067b189"


def verify(folder):
    for key, (_, _, expected) in FILES.items():
        if sha256((folder / key).read_bytes()).hexdigest() != expected:
            raise ValueError("Public source mismatch " + key)
    root = ElementTree.parse(folder / "now30")
    for k, (section, indices, expected) in PINS.items():
        paragraphs = list(root.find(f".//*[@N='{section}']").iter("P"))
        body = "".join("".join(paragraphs[i].itertext()) for i in indices)
        if sha256("".join(body.split()).encode()).hexdigest() != expected:
            raise ValueError("Passage mismatch " + k)
    text = subprocess.check_output(["pdftotext", "-f", "7", "-l", "8", "-layout",
                                    str(folder / "ftrfaq"), "-"]).decode()
    body = " ".join(text.split())
    extract = body[body.index("Company A is exporting a licensed commodity"):body.index("Please note: If the shipment")]
    if sha256(extract.encode()).hexdigest() != FAQ:
        raise ValueError("Census extract mismatch. Check PDF conversion and page footer.")
    print("Verified two source bodies, eight eCFR pins and the Census pp. 7–8 example.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--raw", required=True, type=Path)
    verify(parser.parse_args().raw)
