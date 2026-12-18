"""One accessible shell for a live local review or a labelled offline edition."""
from __future__ import annotations

from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from wse.commerce.wire import need, canonical

HERE = Path(__file__).resolve().parent
ATLAS = HERE.parents[1] / "docs/atlas"
PLATES = ("architecture","roles","flows","counterparty","regulation","evidence","carbon",
          "disclosure","exposure","reconsider","h20","edgar","proxy","compute","receipt","balance","postdraw","overlap","minimum","wiretime","userights","ecosystem","philosophy","memory")
PRIOR = {"architecture","philosophy","memory"}


def assets():
    result = {}
    for key in PLATES:
        for lang in ("en","zh"):
            for screen in ("","-small"):
                path = (ATLAS if key in PRIOR else ATLAS/"commerce") / f"{key}-{lang}{screen}.svg"
                data = path.read_bytes()
                node = ET.fromstring(data)
                ns = "{http://www.w3.org/2000/svg}"
                title, desc = (node.findtext(ns + tag) for tag in ("title","desc"))
                need(title and desc and not node.findall(".//"+ns+"script"),"missing or unsafe illustration")
                result[path.name] = dict(title=title,desc=desc,src="data:image/svg+xml;base64,"+
                                         b64encode(data).decode("ascii"),sha256=sha256(data).hexdigest())
    return result


def sha(text):
    return "'sha256-" + b64encode(sha256(text.encode()).digest()).decode() + "'"


def page(*, token=None, book=None, lang="en", site=False):
    need(bool(token) != bool(book) and lang in ("en","zh"), "select one edition")
    need(not token or re.fullmatch("[A-Za-z0-9_-]{32,128}",token),"invalid request token")
    css=(HERE/"desk.css").read_text()
    js="\n".join((HERE/(name+".js")).read_text() for name in ("desk","clocks","timing","companies","history","review","roles","amounts","trials","principal","service","draw","lease","boot"))
    # Encode the small illustrated edition separately. A missing connection or
    # unsupported decompressor must not quietly switch the source of a result.
    art=canonical(dict(images=assets(),plates=PLATES)).decode().replace("<","\\u003c")
    need("</script" not in js.lower() and "</style" not in css.lower(),"unsafe markup")
    csp=("default-src 'none'; base-uri 'none'; object-src 'none'; form-action 'none'; "
         "img-src data:; style-src "+sha(css)+"; script-src "+sha(js)+"; "
         + ("connect-src 'self'" if token else "connect-src 'none'"))
    html=(HERE/"desk.html").read_text()
    for key,value in dict(language="zh-Hant" if lang=="zh" else "en",
            title="全球商務決策覆核" if lang=="zh" else "Global commerce review",
            pending="正在準備本機紀錄…" if lang=="zh" else "Preparing the local record…",
            token=token or "",policy=escape(csp),style=css,script=js,art=art,book=book or "",
            edition="local" if token else "archive",site="yes" if site else "no").items():
        need(html.count("@@"+key+"@@")==1, "missing template field "+key)
        html=html.replace("@@"+key+"@@",value)
    return html.encode("utf-8")
