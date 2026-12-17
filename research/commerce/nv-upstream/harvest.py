"""Reconstruct selected receipts and quantitative observations from retained raw bodies.

No network access here. Optional acquisition was separate. Run only on the specified
public originals and retain new observations in a separate edition.
"""
from __future__ import annotations

from datetime import datetime, timezone
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
import json
import re
import subprocess
import tarfile

import intake as io

TODAY = "2026-12-17"
NAMES = {
    "nv": "NVIDIA", "ts": "TSMC", "mu": "Micron", "ase": "ASE Technology Holding",
    "am": "Amkor", "asml": "ASML", "sk": "SK hynix", "ss": "Samsung Electronics",
}
SEC = "EDGAR filing date. SEC submissions accession and primary document checked. For an exhibit the filing index dates the parent submission."
PR = "Issuer dateline for this attributed statement. A later rendering can change navigation and summaries. Only the dated body is used."
DATED_PR = "Latest day of the printed dateline and identified article publication or modification stamps converted to UTC. An epoch placeholder cannot override the dateline. Only the attributed article body is used."
RET = "First publication of this rendering unverified. Conservatively eligible from acquisition only."
VERSION = "Vendor release date from nv-branch, supported by versioned archive. Reconstructed chronology. Not a contemporaneous capture."
RIGHTS = {
    "filing": "Issuer disclosure via SEC EDGAR. Metadata, factual extraction and analysis only. Filing availability confers no general redistribution right.",
    "index": "SEC public submissions metadata. Reference to selected accession records only. No contact data included.",
    "release": "Issuer release or blog. Copyright and third-party rights reserved. Independent paraphrase of selected factual statements, no artwork or originals.",
    "technical": "NVIDIA version metadata and technical documentation. No driver code, tables or packages redistributed. Only public identifiers, hashes and source observations.",
    "report": "NVIDIA sustainability report. Publisher retains rights. Aggregate observations only.",
    "policy": "US House committee communication. Public timing and subject only. No endorsement or reliance on cited third-party reports.",
    "call": "TSMC public management statements via issuer-hosted edited transcript. Refinitiv rights reserved. No transcript, analyst commentary or text excerpts included.",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def h(data):
    return sha256(data).hexdigest()


def match(text, expr):
    result = re.search(expr, text, re.I)
    require(result is not None, "no match: " + expr)
    return result


@lru_cache(None)
def content(key):
    m = io.meta(key)
    data = io.read(key)
    require(m["status"] == 200 and h(data) == m["sha256"] and len(data) == m["bytes"], "raw " + key)
    return data


@lru_cache(4)
def text(key):
    content(key)
    return io.txt(key)


def witness(s, m):
    """Offsets count zero-based code points in a normalized, privately held text."""
    return {"start": m.start(), "stop": m.end(), "sha256": h(s[m.start():m.end()].encode())}


def add(sources, key, issuer, kind, known, period, title, locator, root, *, basis=PR, **facts):
    content(key)
    m = io.meta(key)
    require(key not in sources and known <= TODAY == m["retrievedUtc"][:10], key)
    sources[key] = {k: m[k] for k in ("url", "finalUrl", "retrievedUtc", "sha256", "bytes", "modified")}
    sources[key].update(issuer=issuer, kind=kind, known=known, period=period, title=title, locator=locator,
                        root=root, dateBasis=basis, **facts)


def filing(sources, key, locator, parent=None):
    version = parent or key
    org = version.split("-")[0] if "-" in version else version[:-2]
    index = org + "-index"
    if index not in sources:
        add(sources, index, "SEC", "index", TODAY, "retrieval snapshot", NAMES[org] + " submissions",
            "filings.recent, joined on accessionNumber", "SEC-" + org.upper(), basis=RET)
    d = json.loads(content(index))
    rr = d["filings"]["recent"]
    acc = io.meta(key)["url"].split("/")[-2]
    i, = [j for j, x in enumerate(rr["accessionNumber"]) if x.replace("-", "") == acc]
    require(io.meta(version)["url"].endswith("/" + rr["primaryDocument"][i]), "primary entry " + key)
    require(io.meta(version)["url"].split("/")[-3] == str(int(d["cik"])), "cik")
    form, filed, ended = (rr[k][i] for k in ("form", "filingDate", "reportDate"))
    known = max(filed, rr["acceptanceDateTime"][i][:10])
    if form == "SD":
        period = "CY" + str(int(filed[:4]) - 1)
        if parent:
            require(io.meta(key)["url"].split("/")[-1] in io.page(parent).xpath("//a/@href"),
                    "unlinked SD exhibit " + key)
    elif form == "8-K":
        period = "Event " + ended
    else:
        period = "FY" + ended[:4] + " ended " + ended
    root = org.upper() + ("-FY" + ended[2:4] + "-" + form.replace("-", "") if form in ("10-K", "20-F")
                         else "-" + form.replace("-", "") + "-" + filed)
    add(sources, key, NAMES[org], "filing", known, period, form + (" Exhibit 1.01" if parent else ""),
        locator, root, basis=SEC, accession=rr["accessionNumber"][i], acceptedUtc=rr["acceptanceDateTime"][i],
        filingDate=filed, index=index, **({"parent": parent} if parent else {}))


def fab(sources):
    series = []
    pages = {21: (13, 14, 14, 26), 22: (13, 14, 15, 27), 23: (13, 14, 14, 27),
             24: (14, 15, 15, 28), 25: (16, 17, 17, 31)}
    for year, (customers, capacity, capex, volume) in pages.items():
        key = "ts" + str(year)
        filing(sources, key, f"20-F Item 4 p. {customers} customer paragraph, pp. {capacity}–{capex} capacity and capital expenditures, Item 5 p. {volume} wafer shipments table")
        s = text(key)
        customer = match(s, r"We count among our customers.{75,580}?Our Semiconductor Facilities")
        name = "NVIDIA Corporation" in customer.group()
        capacity = match(s, r"our annual capacity \(in 12-inch equivalent wafers\) (was approximately|exceeded) (\d+) million wafers")
        capex = match(s, r"Our capital expenditures in .{3,30}and 20" + str(year) + r" were NT\$.{12,80}?and NT\$ ?([0-9,]+) million")
        ship = match(s, r"Wafer \(12-inch equivalent\) shipment ?\(1\) ([\d,]+) ([\d,]+) — ([\d,]+) ([\d,]+) — \(1\) In thousands")
        require(ship[3] == ship[4], "shipment columns " + key)
        if series:
            require(int(ship[2].replace(",", "")) == series[-1]["shippedK"], "rolled comparison")
        series.append(dict(year=2000+year, source=key, known=sources[key]["known"], namedInParagraph=name,
                           capacityK=1000*int(capacity[2]), capacityRelation="above" if capacity[1] == "exceeded" else "approximately",
                           capexNtdM=int(capex[1].replace(",", "")), shippedK=int(ship[3].replace(",", "")),
                           spans={k: witness(s, v) for k, v in zip(("customer", "capacity", "capex", "volume"),
                           (customer, capacity, capex, ship), strict=True)}))
    return series


def manufacturing(sources):
    series = []
    fields = {
        "wafers": r"Taiwan Semiconductor Manufacturing Company Limited.{0,25}and Samsung Electronics Co\..{0,25}to produce our semiconductor wafers",
        "memory": r"memory from .{0,135}?Samsung(?: Semiconductor, Inc\.)?(?:, or Samsung)?(?:,? and SK Hynix)?\.",
        "consign": "We often consign key components",
        "cowos": "CoWoS technology",
        "substrates": "Ibiden Co. Ltd., Kinsus Interconnect Technology Corporation, and Unimicron Technology Corporation",
        "equipment": "test equipment purchased from",
        "amkor": "Amkor Technology", "spil": "Siliconware Precision Industries", "kyec": "King Yuan Electronics",
    }
    for y, (page, risk) in enumerate([(9, None), (9, 15), (10, 18), (8, 16), (9, 16), (8, 15)], 21):
        k = "nv" + str(y)
        filing(sources, k, f"10-K Item 1 Manufacturing p. {page}" + (f", Item 1A lead times p. {risk}" if risk else ""))
        s = text(k)
        center = s.index("to produce our semiconductor wafers")
        start = s.rfind("Manufacturing We", 0, center)
        stop = s.index("Competition", center)
        require(0 < center - start < 3000 and 250 < stop - center < 3400, k + " scope")
        seg = s[start:stop]
        found = [a for a, b in fields.items() if re.search(b, seg, re.I)]
        require("wafers" in found and "memory" in found and "Micron" in seg and "SK Hynix" in seg, k)
        m = re.search(r"lead time.{0,70}(?:month|year)", s, re.I)
        row = dict(issuer="NVIDIA", year=2000+y, source=k, known=sources[k]["known"], reportedInManufacturing=found,
                   samsungMemory="Samsung Semiconductor, Inc." if "Samsung Semiconductor, Inc." in seg else "Samsung Electronics",
                   h20Token=bool(re.search(r"\bH[ -]?20\b", s, re.I)),
                   section={"start": start, "stop": stop, "sha256": h(seg.encode())})
        if risk:
            require(m is not None, k + " lead times")
            row["leadTimeSpan"] = witness(s, m)
        series.append(row)
    return series


def assurance(sources):
    years = []
    for year in range(22, 27):
        k = "nv-sd" + str(year)
        filing(sources, k, "Form SD, link to issuer's conflict minerals report")
        filing(sources, k + "ex", "Conflict Minerals Report, processing facilities worldwide, RMAP bullets, origin caveat and RCOI", k)
        s = text(k + "ex")
        m = match(s, r"up to (\d+) processing facilities worldwide, of which, as of ([A-Za-z]+ \d+, \d{4}): • (\d+) have been validated by the RMAP as .compliant")
        w = s[m.start():m.end()+1120]
        active = int(match(w, r"• (\d+) were .active")[1])
        other = int(match(w, r"• (\d+) were classified by the RMAP as not in operation")[1])
        review = int(match(w, r"• (\d+) are under review by the RMAP")[1])
        no_audit = int("• One has been identified by the RMAP" in w or "• 1 has not been certified by RMAP" in w)
        caveat = match(s, r"unable to determine.{0,145}the origin of all.{0,21}3TG")
        require(int(m[1]) == int(m[3]) + active + other + review + no_audit, "RMAP categories " + k)
        require("Year Ended December 31, " + str(1999+year) in s, "SD period")
        years.append(dict(year=1999+year, source=k+"ex", known=sources[k]["known"],
                          asOf=datetime.strptime(m[2], "%B %d, %Y").date().isoformat(),
                          upTo=int(m[1]), compliant=int(m[3]), active=active, inactiveOrReclassified=other,
                          unauditedOrUncertified=no_audit, underReview=review, countSpan=witness(s,m),
                          incompleteOriginSpan=witness(s,caveat),
                          responsePct=100 if "received responses from 100% of these suppliers" in s else None))
    return years


def driver_docs(sources):
    add(sources, "nv-branch", "NVIDIA", "technical", TODAY, "release history", "Data center driver releases",
        "535 and 550 driver_info, release_version, release_date", "NV-DRV-INDEX", basis=RET)
    dates = json.loads(content("nv-branch"))
    add(sources, "nv-rel-archive", "NVIDIA", "technical", TODAY, "release archive", "Data center driver archive",
        "535 and 550, February 2024 entries", "NV-DRV-INDEX", basis=RET)
    versions = []
    for key, version, package in [("drv-535-154-05", "535.154.05", None), ("nv-535", "535.161.07", "nv-doc535"),
                                  ("drv-550-54-14", "550.54.14", "nv-doc550"),
                                  ("drv-550-90-07", "550.90.07", None)]:
        branch = version[:3]
        record, = [r for r in dates[branch]["driver_info"] if r["release_version"] == version]
        day = record["release_date"]
        require(version in io.meta(key)["url"] and version in text(key), "driver identity")
        add(sources, key, "NVIDIA", "technical", day, "R"+branch+" "+version, "Supported NVIDIA GPU products",
            "Appendix A, search whole-word H20, PCI device ID 2329", "NV-DRV-" + day[:7], basis=VERSION)
        hits = re.findall(r"\bNVIDIA H20 2329 10DE ([0-9A-F]{4})\b", text(key))
        require(len(hits) == len(re.findall(r"\bH20\b", text(key))), "additional occurrences " + key)
        row = dict(version=version, source=key, known=day, subdeviceIds=hits)
        if package:
            require(version + " (February 2024)" in text("nv-rel-archive"), "driver month")
            path = "./usr/share/doc/nvidia-driver-" + branch + "/html/supportedchips.html"
            # Inspect only the documentation member in memory. No installation or execution.
            stream = subprocess.run(["dpkg-deb", "--fsys-tarfile", "-"], input=content(package),
                                    capture_output=True, check=True).stdout
            with tarfile.open(fileobj=BytesIO(stream)) as tar:
                doc, = (r for r in tar.getmembers() if r.name == path and r.isfile())
                require(tar.extractfile(doc).read() == content(key), "packaged HTML changed")
                row.update(package=package, member=path, memberHash=h(content(key)),
                           memberMtimeUtc=datetime.fromtimestamp(doc.mtime, timezone.utc).isoformat())
            require(row["memberMtimeUtc"][:10] <= day, "postdated member")
            add(sources, package, "NVIDIA", "technical", day, version, "Linux driver documentation member",
                path, "NV-DRV-" + day[:7], basis=VERSION)
        versions.append(row)
    add(sources, "nv-rel-pdf", "NVIDIA", "technical", "2025-08-31", "550.54.14, August 2025 edition",
        "NVIDIA Data Center GPU Driver release notes", "RN-08625-550 v1.0, cover and PDF p. 11",
        "NV-DRV-2024-02", basis="Last day of the stated edition month. Later rendering, excluded from the pre-April reconstruction.")
    add(sources, "rel-550-54-14", "NVIDIA", "technical", "2026-01-09", "550.54.14, updated 2026",
        "Online NVIDIA Data Center GPU Driver release notes", "Last updated and §3, NVIDIA Server Platforms",
        "NV-DRV-2024-02", basis="Last update displayed. Excluded from earlier reconstruction.")
    return versions


def other_filings(sources):
    for key, description, phrase in [
        ("nv-8k22", "Item 8.01, 26 August A100/H100 notice and operations risk", "On August 26, 2022"),
        ("nv-8k23", "Item 8.01, 17 October rule announcement, affected products", "A100, A800, H100, H800"),
        ("nv-8k25", "Item 8.01, 9 and 14 April H20 notices and first-quarter estimate", "H20 integrated circuits"),
        ("mu24", "Item 1, p. 8, DRAM and HBM3E", "8-high 24GB HBM3E"),
        ("mu25", "Items 1 and 1A, HBM3E shipments and cleanroom capacity risk", "higher number of wafers"),
        ("mu26", "Item 1, DRAM and HBM shipments, volume production", "HBM4 36GB 12-high"),
        ("am24", "Item 2 p. 34, Arizona site land and construction plans", "acquired land for the Arizona Facility"),
        ("am25", "Item 2 p. 34, Arizona site status and manufacturing start target", "Manufacturing is expected to begin in the first half of 2028"),
        ("ase25", "20-F definitions p. 3 and Item 4 p. 28, 2018 share exchange", "SPIL became privately held and wholly owned subsidiaries"),
        ("asml25", "Annual Report, p. 174, TSMC supplier recognition in November 2025", "TSMC Supplier"),
    ]:
        filing(sources, key, description)
        m = match(text(key), re.escape(phrase))
        sources[key]["anchor"] = witness(text(key), m)


NEWS = [
    # key, known date, root, short locator, anchor in attributed body
    ("ss-gddr", "2018-08-14", "SS-QUADRO", "Samsung GDDR6, opening Quadro RTX paragraph", "Turing architecture-based Quadro"),
    ("nv-h100", "2022-03-22", "NV-HOPPER", "Hopper announcement, most advanced chip", "TSMC 4N process"),
    ("sk-first", "2022-03-30", "SK-GTC-22", "GTC 2022 exhibit report, first body paragraph", "presented its HBM3"),
    ("sk-h100", "2022-06-08", "SK-HBM3-H100", "HBM3 production, H100 news highlights and sample evaluation", "completed its performance evaluation"),
    ("nv-cu", "2023-03-21", "NV-CULITHO", "Computational lithography, ASML software support plan", "ASML is working closely"),
    ("sk-3esamp", "2023-08-21", "SK-HBM3E", "HBM3E development release, NVIDIA statement", "continuing our collaboration with HBM3E"),
    ("nv-h200", "2023-11-13", "NV-H200", "HGX H200 opening, HBM3e and bandwidth", "141GB of memory"),
    ("mu-hbm2", "2024-02-26", "MU-HBM3E", "Micron production release, first datelined paragraph", "24GB 8H HBM3E"),
    ("ss-hbm", "2024-02-27", "SS-HBM3E", "Samsung HBM3E 12H development, headline and opening", "36 gigabytes"),
    ("nv-b", "2024-03-18", "NV-BLACKWELL", "Blackwell announcement, most powerful chip", "4NP TSMC process"),
    ("nv-cu2", "2024-03-18", "NV-CULITHO-24", "cuLitho production announcement, TSMC statement", "moving NVIDIA cuLitho into production"),
    ("sk-gtc", "2024-03-21", "SK-GTC-24", "SK hynix GTC showcase, HBM3E product discussion", "On March 19, SK hynix announced"),
    ("sk-ts24", "2024-04-19", "SK-TS-HBM4", "SK hynix and TSMC MOU, base die and packaging", "memorandum of understanding with TSMC"),
    ("ts-pr", "2025-03-04", "TS-US-25", "US expansion announcement, five named customers", "Apple, NVIDIA, AMD, Broadcom"),
    ("nv-az", "2025-04-14", "NV-US-25", "AI manufacturing in the US, Phoenix production and Arizona partners", "Amkor and SPIL"),
    ("nv-az2", "2025-10-17", "NV-US-25-OCT", "First US Blackwell wafer celebration, opening paragraph", "reached volume production"),
    ("nv-ss", "2025-10-30", "NV-SS-MEGA", "Samsung AI factory, memory supply collaboration", "supply collaboration for HBM3E and HBM4"),
    ("ss-nv", "2025-10-31", "NV-SS-MEGA", "Samsung AI megafactory plans and HBM4 collaboration", "working together on HBM4"),
    ("ss-gtc", "2026-03-17", "SS-GTC-26", "Samsung GTC exhibit, HBM4 centerpiece", "designed for the NVIDIA Vera Rubin platform"),
    ("nv-ts", "2026-05-31", "NV-TS-FABS", "AI in fabs, production planning and H200", "on NVIDIA H200 GPUs"),
    ("nv-sk", "2026-06-07", "NV-SK-MEM", "Memory partnership, news summary", "codeveloping memory for NVIDIA Vera Rubin"),
    ("sk-my", "2026-06-08", "NV-SK-MEM", "Memory partnership, Seoul dateline", "June 08, 2026"),
    ("sk-26", "2026-07-25", "NV-SK-LOI", "SK Group plans, letters of intent and 2027 target", "signed Letters of Intent"),
    ("ts-award", "2026-11-17", "TS-AWARD-26", "Supplier awards, final alphabetical list", "ASML - Excellent Technology and Production Support"),
]


def article_calendar(key, dateline):
    """Bound an issuer article's current rendering, ignoring navigation and footer times."""
    page = io.page(key)
    metadata = {(k,v) for k,v in re.findall(
        r'"(datePublished|dateModified)"\s*:\s*"([0-9T:+.Z-]+)"', content(key).decode("utf-8"))}
    for node in page.xpath("//meta[@content]"):
        field = node.get("property") or node.get("name")
        if field in {"article:published_time", "article:modified_time", "date"}:
            metadata.add((field, node.get("content")))
    days = [dateline]
    rows = []
    for field,value in sorted(metadata):
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        require(dt.tzinfo is not None, "article UTC offset " + key)
        utc = dt.astimezone(timezone.utc).date().isoformat()
        rows.append({"field":field, "instant":value, "utcDay":utc})
        days.append(utc)
    extra = {"dateline": dateline, "articleStamps":rows}
    if key in ("nv-az","nv-az2"):
        paras = " ".join(" ".join(x.itertext()) for x in page.xpath("//main//p"))
        require(len(paras)>100, "article paragraphs " + key)
        extra["paragraphDigest"] = h(" ".join(paras.split()).encode())
    return max(days), extra


def other(sources):
    for key, day, root, loc, phrase in NEWS:
        org = NAMES[key.split("-")[0]]
        s = text(key)
        stamp = datetime.fromisoformat(day).strftime("%B %d, %Y").replace(" 0", " ")
        if key.startswith("ts-"):
            stamp = day.replace("-", "/")
        if key == "sk-my":
            stamp = "June 08, 2026"
        require(stamp in s, "missing issue date " + key + " " + stamp)
        m = match(s, re.escape(phrase))
        known, dates = article_calendar(key, day)
        add(sources, key, org, "release", known, "Release " + day, loc.split(",")[0], loc, root,
            basis=DATED_PR if dates["articleStamps"] else PR, anchor=witness(s, m), **dates)
    for key, day, page, scope in [
        ("ts-call24q2", "2024-07-18", 13, "Chair on supply mix and shared and distinct CoWoS tool requirements"),
        ("ts-call24q4", "2025-01-16", 14, "Chair on tight CoWoS capacity"),
        ("ts-call25q1", "2025-04-17", 5, "Management ambition to double CoWoS capacity in 2025"),
    ]:
        add(sources, key, "TSMC", "call", day, "Earnings call " + day, "TSMC management, " + key[-4:],
            "Management statement, PDF p. " + str(page) + ", " + scope, "TS-" + key[-4:].upper() + "-CALL",
            basis="Issuer public call date and time on transcript cover. Management speech only. The edited PDF appeared later, never used as a contemporaneous artifact.")
        pages = io.pdf(key)
        dt = datetime.fromisoformat(day)
        require(dt.strftime("%B %d, %Y").upper() in " ".join(pages[0].upper().split()), "call date")
        require("cowos" in pages[page-1].lower(), "call page")
    for k, page, year, individual, span in [
        ("nv-r21",32,2021,55,95), ("nv-r22",38,2022,70,93), ("nv-r23",12,2023,25,93),
        ("nv-r24",19,2024,67,93), ("nv-rep25",20,2025,48,91), ("nv-rep26",21,2026,45,93)]:
        add(sources, k, "NVIDIA", "report", TODAY, "FY"+str(year),
            "NVIDIA supplier audit disclosure" if year < 2025 else "NVIDIA Sustainability Report",
            f"PDF p. {page}, VAP audit coverage of strategic suppliers, in year and over two years",
            "NV-SUST-"+str(year), basis=RET, reviewedInYear=individual, reviewedInTwo=span)
        s = io.pdf(k)[page-1]
        require("VAP" in s and str(individual)+"%" in s and str(span)+"%" in s, "VAP page")
    for k, title, locator in [
        ("us-jan-date", "Committee letter publication", "January 30, 2025 dateline and PDF link"),
        ("us-jan", "Request for export control review", "Letter dated January 29, p. 1, first paragraph"),
    ]:
        add(sources, k, "US House Select Committee on the CCP", "policy", "2025-01-30",
            "Letter dated 2025-01-29", title, locator, "US-HOUSE-2025-01-H20",
            basis="Public posting event only. Later index revisions excluded as evidence of earlier wording. PDF creation and modification, response metadata and publication stamps support a reconstructed policy watch. Same family as CT-037.")
    links = io.page("us-jan-date").xpath("//a/@href")
    letter_url = io.meta("us-jan")["url"]
    require("January 30, 2025" in text("us-jan-date") and
            (letter_url in links or letter_url[6:] in links), "public letter date and URL")
    first = " ".join(io.pdf("us-jan")[0].split())
    require("January 29, 2025" in first and "placing an export control on Nvidia’s H20" in first,
            "letter request")
    _, dates = article_calendar("us-jan-date", "2025-01-30")
    sources["us-jan-date"].update(dates)
    require(any(s["field"]=="article:published_time" and s["utcDay"]=="2025-01-30"
                for s in dates["articleStamps"]), "posting event")
    info = subprocess.run(["pdfinfo","-isodates","-"], input=content("us-jan"),
                          check=True, capture_output=True).stdout.decode()
    stamps = dict(re.findall(r"(?m)^(CreationDate|ModDate):\s*(\S+)", info))
    require(set(stamps)=={"CreationDate","ModDate"} and
            all(s.startswith("2025-01-29") for s in stamps.values()), "letter dates")
    sources["us-jan"].update(pdfTimes=stamps)


def build():
    sources = {}
    observations = {"version": "upstream-observations/1", "manufacturing": manufacturing(sources),
                    "wafer": fab(sources), "minerals": assurance(sources), "drivers": driver_docs(sources)}
    other_filings(sources)
    other(sources)
    ledger = {
        "version": "upstream-public/1", "acquired": TODAY, "owner": "WSE upstream research",
        "review": "Research only. Management assertions, filing facts and technical records have separate scope. No transactions authenticated.",
        "rights": RIGHTS, "certainty": "Dates refer to statements or reconstructed release availability. No guarantee of identical historical webpage bytes. Public observation of a confidential notice begins at the public filing.",
        "reproduction": "SHA-256 of response bytes before local gzip. HTML offsets are half-open Python character indices over lxml HTML itertext with whitespace collapsed, see intake.py. PDF pages are one-based including covers.",
        "sources": sources,
        "excludedAttempts": [io.meta(k) for k in ("nv-rep24","sk-h3nv","sk-h3early","nv-rel-pdf2","nv-rel-pdf3","mu-hbm")],
    }
    return ledger, observations
