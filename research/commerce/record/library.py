"""Regenerate the annotated study index and reject unmapped research groups.

Each study owns its evidence, retained results, methods and reproduction notes.
Does not change any of the signed or pinned research material.
"""
import argparse
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
MARK="<!-- study index -->"


def resolve(key, zh):
    base=ROOT/key
    if not base.is_dir():
        if not base.is_file():
            raise ValueError(key)
        if zh and base.suffix==".md":
            translated=base.with_suffix(".zh-Hant.md")
            if translated.is_file():
                return translated.relative_to(ROOT).as_posix()
        return key
    options=["README.md"]
    if zh:
        options=["README.zh-Hant.md","zh-Hant.md","摘要.md",*options]
    for file in options:
        if (base/file).is_file():
            return f"{key}/{file}"
    raise ValueError("No reading path for "+key)


def render(zh=False):
    out=[]
    valid=set()
    rows=(HERE/"library.txt").read_text().splitlines()
    for row in rows:
        if not row or row[0]=="#":
            continue
        key,en,tc=row.split("|")
        title=tc if zh else en
        if key.startswith("@"):
            if out:
                out.append("")
            out.extend(("### "+title,""))
            continue
        target=resolve(key,zh)
        if target in valid:
            raise ValueError("Duplicate "+target)
        valid.add(target)
        out.append(f"* [{title}]({target})")
    folders={p.name for p in ROOT.iterdir() if p.is_dir() and p.name!="__pycache__"}
    served={x.split("/")[0] for x in valid}
    if served!=folders:
        raise ValueError(f"Unexpected or unindexed research folders {served ^ folders}")
    return "\n".join(out)+"\n"


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    for name,zh in (("README.md",False), ("README.zh-Hant.md",True)):
        path=ROOT/name
        actual=path.read_text()
        top, _rest=actual.split(MARK)
        expected=top+MARK+"\n\n"+render(zh)
        if args.write:
            path.write_text(expected)
        elif expected!=actual:
            raise ValueError("Index drift in "+name)
        print(name,len(render(zh).split("* ["))-1,"study links")


if __name__=="__main__":
    main()
