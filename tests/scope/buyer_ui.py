"""Check the buyer decision, bid arithmetic, evidence revisions and local exports."""

import argparse
from decimal import Decimal
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from tests.scope.check_ui import WAIT, shot, upload, workspace
from tests.scope.decision_ui import BLOCKED, REVIEW, download, record, submit
from wse.records import ROOT, decode_json, load


# Fictional quote. The incremental cost of the higher standard is USD 2 per unit.
BID = dict(units="10000", price="100", unitCost="80", extraCost="2", premium="0",
           investment="10000", baseBps="40", offerBps="50")
PARITY = dict(baseContribution=200000, offerContribution=180000, incrementalNet=0, ifLost=-10000,
              parityNet=0, requiredPremium=0, requiredWinPct=50, maxSpend=10000)


def energy(page, covered, qualified, expected, fit):
    page.locator("#edit").click()
    page.locator("#proposal [name=coveredKwh]").fill(str(covered))
    page.locator("#proposal [name=qualifiedKwh]").fill(str(qualified))
    result = submit(page, "#assess", expected)
    assert result["energy"]["fit"] == fit
    expect(page.locator("#balance")).to_have_attribute("data-fit", fit)
    return result


def offer(page, expected, status, **values):
    page.locator("#money").click()
    form = page.locator("#assumptions")
    if "basis" in values:
        for key in values:
            expect(form.locator(f"[name={key}]")).to_have_value("")
        form.locator("[name=currency]").select_option("USD")
    for key, value in values.items():
        form.locator(f"[name={key}]").fill(value)
    response = submit(page, "#assumptions .primary", status)
    for key, number in expected.items():
        assert Decimal(response["bid"][key]) == Decimal(number), (key, response["bid"][key])
        metric = page.locator(f"[data-bid={key}]")
        text = metric.inner_text().replace(",", "").replace("−", "-")
        assert Decimal(re.search(r"-?\d+(?:\.\d+)?", text)[0]) == Decimal(number), text
    return response


def check_exports(page, result, basis, limits, quote, suffix):
    saved = download(page, "#save")
    packet = decode_json(saved)
    assert packet["example"] is False
    assert packet["version"] == "decision-history/2"
    assert packet["head"] == packet["history"][-1]["revision"]
    assert packet["legacy"] is None
    history = packet["history"]
    blank = history[0]["draft"]
    assert not blank["records"]
    assert all(v is None for k in ("bid", "energy") for v in blank[k].values())
    assert history[-1]["digest"] == result["digest"]
    draft = history[-1]["draft"]
    assert draft["profile"] == "buyer" and draft["currency"] == "USD"
    assert draft["energy"] == {"coveredKwh": 1200000, "qualifiedKwh": 1200000}
    bid = draft["bid"]
    assert bid["basis"] == basis and bid["units"] == 10000
    assert bid["baseBps"] == 4000 and bid["offerBps"] == 0
    assert bid["premium"] == "0.0123"
    assert all(bid[k] == BID[k] for k in ("price", "unitCost", "extraCost", "investment"))
    assert [r["state"] for r in draft["records"]] == ["no", "yes"]

    brief = download(page, "#brief").decode()
    for text in (basis, limits, quote, "USD", "0.0123", result["digest"]):
        assert text in brief, text
    for key in ("incrementalNet", "ifLost", "requiredWinPct", "requiredPremium"):
        assert page.locator(f"[data-bid={key}]").inner_text() in brief
    warning = page.locator("#costs .warning").filter(has_text="0%")
    expect(warning).to_be_visible()
    assert warning.inner_text() in brief
    page.emulate_media(media="print")
    expect(page.locator("#paper")).to_be_visible()
    expect(page.locator("#paper")).to_contain_text(limits)
    expect(page.locator("#workspace")).to_be_hidden()
    page.emulate_media(media="screen")

    page.reload()
    expect(page.locator("#proposal")).to_be_visible()
    upload(page, "#file", "bid.json", saved)
    expect(page.locator("#outcome")).to_have_attribute("data-status", REVIEW, timeout=WAIT)
    assert decode_json(download(page, "#save")) == packet
    assert download(page, "#brief").decode() == brief
    if suffix == "en-1440":
        with TemporaryDirectory() as folder:
            path = Path(folder) / "bid.json"
            path.write_bytes(saved)
            replay = decode_json(subprocess.check_output([sys.executable, "-m", "wse.decision", path]))
        assert replay["digest"] == result["digest"] and replay["bid"] == result["bid"]


def legacy_copy(page, zh):
    # Existing assessments retain their identities. The first edit needs an explicit copy.
    old_file = ROOT / "runs/decision/offer.json"
    source = load(old_file)
    with page.expect_response("**/api/decision-open") as response:
        upload(page, "#file", "offer.json", old_file.read_bytes())
    assert response.value.json()["historyIntegrity"]["mode"] == "legacy-unlinked"
    warning = page.locator("#legacy-warning")
    expect(warning).to_contain_text("未串連" if zh else "unlinked")
    assert warning.inner_text() in download(page, "#brief").decode()
    assert decode_json(download(page, "#save")) == source
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    dialogs = []
    def choose(dialog):
        dialogs.append(dialog.message)
        (dialog.dismiss if len(dialogs) == 1 else dialog.accept)()

    page.on("dialog", choose)
    page.locator("#money").click()
    page.locator("#assumptions [name=premium]").fill("6")
    submit_button = page.locator("#assumptions .primary")
    with page.expect_response("**/api/decision"):
        submit_button.press("Enter")
    expect(submit_button).to_be_enabled()
    expect(page.locator("dialog")).to_be_visible()
    expect(page.locator("dialog[aria-busy]")).to_have_count(0)
    submit(page, "#assumptions .primary", REVIEW)
    assert len(dialogs) == 2 and all(("副本" if zh else "copy") in msg for msg in dialogs)
    page.remove_listener("dialog", choose)
    expect(warning).to_contain_text("前 6 次" if zh else "first 6")
    saved = download(page, "#save")
    packet = decode_json(saved)
    assert packet["version"] == "decision-history/2"
    assert len(packet["history"]) == 7
    assert packet["legacy"] == {"count": 6, "checksum": source["checksum"]}
    assert packet["head"] in download(page, "#brief").decode()
    with page.expect_response("**/api/decision-open") as migrated:
        upload(page, "#file", "copy.json", saved)
    assert migrated.value.json()["historyIntegrity"]["mode"] == "linked-from-legacy"
    expect(warning).to_contain_text("前 6 次" if zh else "first 6")
    assert decode_json(download(page, "#save")) == packet


def exercise(page, root, lang, output):
    errors = []
    page.set_default_timeout(WAIT)
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.on("request", lambda req: errors.append(req.url) if req.url.startswith(("https:", "http:"))
            and not req.url.startswith(root) else None)
    zh = lang == "zh-Hant"
    mobile = page.viewport_size["width"] < 500
    suffix = f"{lang}-{page.viewport_size['width']}"
    page.goto(root + "decision.html?lang=" + lang + ("&profile=buyer" if mobile else ""))
    buyer = page.locator("[name=profile][value=buyer]")
    if not mobile:
        buyer.check()
    expect(buyer).to_be_checked()
    expect(page.locator("html")).to_have_attribute("lang", lang)
    assert page.locator("#proposal input").evaluate_all("inputs => inputs.every(i => i.value === '')")
    shot(page, output, "buyer-empty-" + suffix)

    # Changing the language must not replace a partially entered quantity or an explicit zero.
    covered = page.locator("#proposal [name=coveredKwh]")
    renewable = page.locator("#proposal [name=qualifiedKwh]")
    covered.fill("1200000")
    renewable.fill("0")
    for target in ("en" if zh else "zh-Hant", lang):
        page.locator("#lang").click()
        expect(page.locator("html")).to_have_attribute("lang", target)
        expect(covered).to_have_value("1200000")
        expect(renewable).to_have_value("0")
    covered.clear()
    renewable.clear()

    proposal = dict(entity="模擬供應商" if zh else "Fictional Parts Works", site="All facilities",
                    object="RFQ 24 / housing assembly / global / FY2026", owner="王潔" if zh else "Jamie Wu",
                    date="2027-04-20", cutoff="2027-04-15")
    for key, value in proposal.items():
        page.locator(f"#proposal [name={key}]").fill(value)
    blank = submit(page, "#assess", REVIEW)
    assert all(check["fit"] == "missing" for check in blank["checks"] if check["id"] != "balance")
    assert blank["energy"]["fit"] == "unknown" and blank["energy"]["gapKwh"] is None
    expect(page.locator("#balance")).to_have_attribute("data-fit", "unknown")
    expect(page.locator("[data-add=balance]")).to_have_count(0)
    assert all(blank["bid"][key] is None for key in PARITY)
    quote = "無法證明 Apple 已報價" if zh else "no Apple quote"
    expect(page.locator("#outcome")).to_contain_text(quote)
    limits = page.locator("#costs .bid-limits")
    expect(limits).to_contain_text("聲譽" if zh else "reputation")

    basis = "虛構損益試算表 §2" if zh else "Fictional margin worksheet §2"
    offer(page, PARITY, REVIEW, **BID, basis=basis)
    page.locator("#costs").evaluate("el => el.scrollIntoView({block:'start'})")
    shot(page, output, "buyer-parity-" + suffix)

    # A profitable scenario must never clear a failed evidence check.
    energy(page, 0, 0, REVIEW, "unknown")
    energy(page, 1200000, 1200000, REVIEW, "matched")
    first = record(page, "power", "no", "Review A · §1", "2027-04-11", BLOCKED)
    assert first["state"] == "no"
    # A complete sum is still possible with failed or withdrawn evidence.
    quantity = "數量無缺口" if zh else "No quantity gap"
    expect(page.locator("#balance h3")).to_contain_text(quantity)
    assert quantity in download(page, "#brief").decode()
    offer(page, dict(offerContribution=180123, incrementalNet="61.5", parityNet=0,
                     maxSpend="10061.5", requiredWinPct="49.965857"),
          BLOCKED, premium="0.0123")
    shot(page, output, "buyer-blocked-" + suffix)
    updated = record(page, "power", "yes", "Revision B · §2", "2027-04-12", REVIEW)
    assert updated["state"] == "yes"
    for ref in ("Review A · §1", "Revision B · §2"):
        expect(page.locator(".compare")).to_contain_text(ref)

    # The earlier power record covers the original quantities only.
    shortfall = energy(page, 1200000, 900000, BLOCKED, "shortfall")
    assert shortfall["energy"]["gapKwh"] == 300000
    gap = "數量不足" if zh else "Quantity shortfall"
    expect(page.locator("#balance h3")).to_contain_text(gap)
    expect(page.locator(".compare")).to_contain_text(f"{quantity} → {gap}")
    expect(page.locator("[data-energy=gapKwh]")).to_have_text("300,000 kWh")
    assert next(c for c in shortfall["checks"] if c["id"] == "power")["fit"] == "wrong-scope"
    if mobile:
        page.locator("#balance").evaluate("el => el.scrollIntoView({block:'center'})")
    shot(page, output, "buyer-shortfall-" + suffix)
    energy(page, 1200000, 1200000, REVIEW, "matched")

    # At zero chance of winning, no premium can recover the upfront investment.
    lost = offer(page, dict(incrementalNet=-90000, parityNet=-90000, ifLost=-10000), REVIEW, offerBps="0")
    assert lost["bid"]["requiredPremium"] is None
    expect(page.locator("[data-bid=requiredPremium]")).to_have_text("加價無效" if zh else "No effect")
    scope = lost["accountability"]
    assert scope["owner"] == proposal["owner"] and scope["publicReleaseAuthorized"] is False
    assert all(scope[k] is None for k in ("buyerAcceptance", "verifiedPricePremium", "reputationValue"))
    page.locator("#costs").evaluate("el => el.scrollIntoView({block:'start'})")
    shot(page, output, "buyer-loss-" + suffix)
    check_exports(page, lost, basis, limits.inner_text(), quote, suffix)

    page.locator("#new").click()
    buyer.check()
    page.locator("#example").click()
    expect(page.locator(".fiction")).to_be_visible(timeout=WAIT)
    expect(page.locator("#balance")).to_have_attribute("data-fit", "shortfall")
    expect(page.locator("[data-energy=gapKwh]")).to_contain_text("300,000")
    sample = decode_json(download(page, "#save"))
    draft = sample["history"][-1]["draft"]
    assert sample["example"] and draft["profile"] == "buyer"
    assert draft["energy"] == {"coveredKwh": 1200000, "qualifiedKwh": 900000}
    assert draft["bid"]["premium"] == "0"
    if suffix in ("en-1440", "zh-Hant-390"):
        legacy_copy(page, zh)
    assert not errors, errors
    print("Buyer quote, evidence change, parity, lost order and replay passed", suffix, flush=True)


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--output", type=Path, help="Write screenshots to a new or empty directory")
    output = cli.parse_args().output
    if output and output.exists() and any(output.iterdir()):
        cli.error("Choose a new or empty output directory.")
    with workspace() as root, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN"))
        for width in (1440, 390):
            mobile = width < 500
            for lang in ("en", "zh-Hant"):
                context = browser.new_context(
                    viewport={"width": width, "height": 844 if mobile else 960},
                    has_touch=mobile, is_mobile=mobile, reduced_motion="reduce",
                )
                exercise(context.new_page(), root, lang, output)
                context.close()
        browser.close()


if __name__ == "__main__":
    main()
