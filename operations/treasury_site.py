"""Prepare the supplier reader and visual atlas alongside the decision examples.

The overlay targets the Pages tree at c6426736b27f484c36d4a479f8d85e360afc0775.
Its input only needs index.html and site-manifest.json from that tree. Apply the
output *on top of* that same tree. It is not a standalone website. For a full
build, use media/sign/stage_playback.py --reader with the original film input.
"""

from pathlib import PurePosixPath

from apps.scope.chooser import assets as reviews
from wse import advance_site
from wse.records import canonical, decode_json, digest

BASE_MANIFEST = "dd5704f20b69c5e872530b8b69c0b04d95333e6d311ed49f611207954b160c7d"
LANGUAGES = {"index.html", "zh-Hant.html"}
READER_FILES = LANGUAGES | {"reader.css", "reader.js", "reader-data.js"}
ROUTES = ("/treasury/", "/atlas/")


def assets():
    """Never stage the private editor, local requests or an arbitrary directory."""
    from apps.treasury.public_site import assets as reader_assets
    from apps.atlas.build import assets as atlas_assets

    reader = reader_assets()
    atlas = atlas_assets()
    if set(reader) != READER_FILES or not LANGUAGES.issubset(atlas):
        raise ValueError("Check the prepared reader and atlas inventories")
    files = {}
    for route, group in (("treasury", reader), ("atlas", atlas)):
        for name, content in group.items():
            path = PurePosixPath(name)
            if (not path.parts or path.is_absolute() or ".." in path.parts or "\\" in name
                    or path.as_posix() != name or not isinstance(content, bytes) or not content):
                raise ValueError("Unexpected public asset: " + name)
            files[route + "/" + name] = content
    return files


def landing(html):
    """The distribution builder and the small Pages update use identical links."""
    changes = (
        ('<div class="first-steps"><a href="#executive" id="try-brief">'
         '<span data-zh="比較買方回覆">Compare buyer replies</span> <span aria-hidden="true">↓</span></a>'
         '<a id="find-case" href="reviews/" data-zh="選擇決策案例 →">Choose a decision →</a></div>',
         '''<div class="first-steps">
        <a id="payee-review" href="treasury/" data-zh="收款人變更">Payee change</a>
        <a id="try-brief" href="#executive" data-zh="買方回覆">Buyer replies</a>
        <a id="visual-atlas" href="atlas/" data-zh="圖解導覽">Visual Atlas</a>
        <a id="find-case" href="reviews/" data-zh="全部案例">All cases</a>
      </div>'''),
        ('$("#find-case").href = "reviews/" + t("", "zh-Hant.html");',
         '$("#payee-review").href = "treasury/" + t("", "zh-Hant.html");\n'
         '    $("#visual-atlas").href = "atlas/" + t("", "zh-Hant.html");\n'
         '    $("#find-case").href = "reviews/" + t("", "zh-Hant.html");'),
        ('</style>', '''
.first-steps { display:grid;grid-template-columns:repeat(2,minmax(0,1fr));align-items:center;
  gap:0 1.25rem;margin-top:.5rem }
#opening .first-steps a { display:flex;align-items:center;justify-content:space-between;min-height:44px;margin:0;
  color:var(--teal);font-weight:650;text-decoration:none;border-top:1px solid var(--rule) }
#opening .first-steps a::after { content:"→";color:var(--accent);font-size:1.2rem }
#opening .first-steps #try-brief::after { content:"↓" }
#opening .first-steps a:hover { text-decoration:underline }
@media (max-width:480px) { .first-steps a { font-size:.93rem } }
</style>'''),
    )
    for original, updated in changes:
        if html.count(original) != 1:
            raise ValueError("Review the homepage before adding the treasury link")
        html = html.replace(original, updated)
    return html


def overlay(base, output):
    """Write only changed files plus the updated inventory. Never deploy."""
    manifest = (base / "site-manifest.json").read_bytes()
    if digest(manifest) != BASE_MANIFEST:
        raise ValueError("Expected the reviewed Pages manifest")
    site = decode_json(manifest)
    html = (base / "index.html").read_bytes()
    if digest(html) != site["files"]["index.html"]:
        raise ValueError("Homepage differs from the Pages manifest")
    if output.resolve().is_relative_to(base.resolve()):
        raise ValueError("Use a separate output directory")
    files = assets()
    files["index.html"] = landing(html.decode()).encode()
    files["advance/index.html"] = advance_site.page().encode()
    files.update(reviews(False, "main", reader=True))
    output.mkdir(parents=True)
    for name, data in files.items():
        sha = digest(data)
        if sha != site["files"].get(name):
            path = output / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            site["files"][name] = sha
    site["routes"].extend(ROUTES)
    site["artifactId"] = digest(canonical(site["files"]))
    (output / "site-manifest.json").write_bytes(canonical(site))
    print(site["artifactId"], len(site["files"]), "files after overlay")
