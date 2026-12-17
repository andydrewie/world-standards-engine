"""Compare prior NVIDIA study anchors with authorized bodies, independently of current edits."""
from argparse import ArgumentParser
import json
from pathlib import Path
import subprocess

from verify import HERE, digest, project, read, require

PRIOR = "734ffeef638eb6044c360cf51206ade02dc88a18"
PINS = {"sources.json":"c64f2886aeb4f0a9843cf8a1ed5780c23ef03cda6887096f71115d456727fe69",
        "anchors.json":"af950fa11cbc4a566c643c8e4dd29e0699a075c202a788cf7214592ecd5a345d"}


def prior(path, name):
    if path:
        raw = (path / name).read_bytes()
    else:
        raw = subprocess.run(["git", "-C", str(HERE), "show",
                              PRIOR + ":research/commerce/nvidia/" + name],
                             capture_output=True, check=True).stdout
    require(digest(raw) == PINS[name], "obtain the original version of " + name)
    return json.loads(raw)


def span(units, start, end):
    require(1 <= start <= end <= len(units), "bad source projection")
    return digest("\n".join(units[start-1:end]).encode("utf-8"))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path,
                        help="optional original bodies matching legacy-review.json, e.g. A22.raw")
    parser.add_argument("--prior", type=Path, help="original pinned files if Git history unavailable")
    args = parser.parse_args()
    sources = prior(args.prior, "sources.json")["sources"]
    anchors = prior(args.prior, "anchors.json")["documents"]
    records = read("legacy-review")
    require(records["originalGitCommit"] == PRIOR, "wrong commit")
    same = matches = count = replayed = 0
    for source, row in zip(sources, records["observations"], strict=True):
        key = source["id"]
        require(row["source"] == key and row["url"] == source["url"], "wrong source")
        spec = anchors[key]
        require(len(spec["spans"]) == len(row["spanChecks"]), "wrong checks")
        require(row["sameBody"] == (row["observedSHA256"] == source["sha256"]), "wrong body")
        same += row["sameBody"]
        matches += sum(row["spanChecks"])
        count += len(spec["spans"])
        if not args.directory:
            continue
        with (args.directory / (key + ".raw")).open("rb") as stream:
            raw = stream.read(row["bytes"] + 1)
        require(len(raw) == row["bytes"] and digest(raw) == row["observedSHA256"],
                "newer or different body for " + key)
        if spec["mode"] == "pdf-page":
            pages = project(raw, "pdf-physical")
            active = [i for i, page in enumerate(pages, 1) if page]
            units = [p for p in pages if p]
            require(len(pages) == row["pdfPages"], key)
            require([i for i, page in enumerate(pages, 1) if not page] == row["noExtractedText"], key)
            require([[active[i-1], active[j-1]] for i,j,_ in spec["spans"]] == row["physicalSpans"], key)
            if key == "TETERT":
                i, j, expected = row["suggestedLegacyUnits"]
                require([active[i-1], active[j-1]] == [16, 17], "wrong correction")
                require(span(units, i, j) == span(pages, 16, 17) == expected, "wrong correction")
        elif spec["mode"] == "json-body":
            units = [" ".join(raw.decode("utf-8").splitlines())]
        else:
            units = project(raw, spec["mode"])
        require([span(units, i, j) == sha for i,j,sha in spec["spans"]] == row["spanChecks"], key)
        replayed += 1
    print(json.dumps({"documents":len(sources), "recordedSameBody":same, "spans":count,
                      "recordedMatchingSpans":matches, "originalBodiesReplayedThisRun":replayed}))


if __name__ == "__main__":
    main()
