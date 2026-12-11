"""Check both languages, entity switches, source traces and export in the Taiwan explorer."""

import argparse
import os
from pathlib import Path
import re
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

from apps.explorer.server import ExplorerHandler, ThreadingHTTPServer
from tests.explorer.check import matches, no_overflow, screenshot

ASSESSMENT = "/api/taiwan/assess"
FINANCIAL_SCOPE = "tw.reuse.financial-scope"
COMPARABILITY = "tw.reuse.sustainability-comparability"
JP_NOTICE = "jp.wpca.art5.new-installation-notice"
JP_WAIT = "jp.wpca.art9.installation-wait"


def _finding(result, rule_id):
    option = next(item for item in result["alternatives"] if item["id"] == result["proposedAlternativeId"])
    return next(item for item in option["findings"] if item["ruleId"] == rule_id)


def _request(page, action, *, company, workflow, variant):
    def intended(response):
        if urlsplit(response.url).path != ASSESSMENT or response.request.method != "POST":
            return False
        body = response.request.post_data_json
        return (
            body.get("companyId") == company and body.get("workflowId") == workflow
            and body.get("variant", body.get("overrides", {}).get("variant")) == variant
        )

    with page.expect_response(intended, timeout=120000) as returned:
        action()
    response = returned.value
    matches(response.status, 200, "Taiwan assessment response")
    result = response.json()
    matches(result["companyId"], company, "Assessed company")
    matches(result["workflowId"], workflow, "Assessed workflow")
    expect(page.locator("#tw-result")).to_have_attribute("data-status", result["status"])
    expect(page.locator("#tw-result")).to_have_attribute("aria-busy", "false")
    expect(page.locator("#tw-download")).to_be_enabled(timeout=30000)
    return result


def _select(page, control, value, *, company, workflow, variant="baseline"):
    return _request(
        page, lambda: page.locator(f"#tw-{control}").select_option(value),
        company=company, workflow=workflow, variant=variant,
    )


def _brief(page, company, *, mobile=False):
    with page.expect_download(timeout=30000) as collected:
        download = page.locator("#tw-download")
        if mobile:
            download.tap()
        else:
            download.click()
    file = collected.value
    name = file.suggested_filename
    if not name.lower().endswith((".md", ".txt")):
        raise RuntimeError(f"Expected readable text or Markdown, got {name}")
    content = file.path().read_text(encoding="utf-8")
    if not re.search(company, content, flags=re.IGNORECASE):
        raise RuntimeError("The downloaded brief does not identify the assessed company.")
    if "https://" not in content:
        raise RuntimeError("The downloaded brief did not carry source links.")
    for label, terms in (
        ("sources", r"sources?|authority|來源|法源"),
        ("requirements", r"requirements?|findings?|要求|適用"),
        ("evidence gaps", r"evidence gaps?|gaps?|unresolved|缺口|未決|待確認"),
        ("actions", r"actions?|preparation|next steps|行動|措施|準備"),
    ):
        if not re.search(terms, content, re.IGNORECASE):
            raise RuntimeError(f"The downloaded brief lacks {label}.")
    return content


def _outage(route):
    route.fulfill(status=503, json={"error": "Injected Taiwan evaluator outage"})


def _reporting_detail(page, brief, details):
    for text in details:
        expect(page.get_by_text(text).first).to_be_visible()
        if text not in brief:
            raise RuntimeError(f"The brief omits reporting evidence {text!r}.")


def desktop(browser, url, images):
    page = browser.new_page(viewport={"width": 1440, "height": 1000}, accept_downloads=True)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    preparing = _request(page, lambda: page.goto(url), company="tsmc",
                         workflow="regulatory-change", variant="baseline")
    expect(page.locator("#tw-company")).to_be_enabled(timeout=30000)
    page.locator("#tw-language").select_option("en")
    expect(page.locator("html")).to_have_attribute("lang", "en")

    matches(preparing["status"], "review-required", "TSMC preparation retains internal evidence gaps")
    expect(page.get_by_role("heading", name="Issuer requirements and change impact")).to_be_visible()
    no_overflow(page, "Taiwan regulatory desktop")
    screenshot(page, images, "taiwan-regulatory-desktop.png")

    changed_company = _select(page, "company", "umc", company="umc", workflow="regulatory-change")
    actor_before = preparing["scope"]["legalContexts"][0]["actor"]
    actor_after = changed_company["scope"]["legalContexts"][0]["actor"]
    if actor_before == actor_after:
        raise RuntimeError("The company switch did not change the Taiwan issuer.")
    matches(changed_company["evaluator"]["binarySha256"], preparing["evaluator"]["binarySha256"],
            "One authoritative evaluator across issuer packages")
    comparisons = _select(page, "workflow", "fact-reuse", company="umc", workflow="fact-reuse")
    matches(_finding(comparisons, FINANCIAL_SCOPE)["evaluation"], "satisfied", "UMC scoped financial fact")
    matches(_finding(comparisons, COMPARABILITY)["evaluation"], "condition-unmet",
            "UMC changed KPI boundary")
    expect(page.get_by_text(re.compile(r"82\.3")).first).to_be_visible(timeout=15000)
    expect(page.get_by_text(re.compile(r"85\.6")).first).to_be_visible(timeout=15000)
    no_overflow(page, "Taiwan comparability desktop")
    page.get_by_text("Common assurance scope · Evidence required").scroll_into_view_if_needed()
    screenshot(page, images, "taiwan-umc-comparability-desktop.png")
    brief = _brief(page, "UMC")
    _reporting_detail(page, brief, (
        "82.3 %", "85.6 %",
        "Common assurance scope · Evidence required",
        "SGS covered specified 2025 performance.",
        "Reporting period · 2024-01-01 – 2024-12-31",
        "Reporting period · 2025-01-01 – 2025-12-31",
        "Reporting boundary · UMC issuer only",
        "Reporting boundary · UMC, HJ, USCXM, Wavetek and USJC",
        "Evidence type · Company disclosure",
    ))
    wrong_currency = _select(page, "variant", "wrong-currency", company="umc", workflow="fact-reuse",
                             variant="wrong-currency")
    matches(_finding(wrong_currency, FINANCIAL_SCOPE)["evaluation"], "condition-unmet",
            "A different currency invalidates the reuse prerequisite")
    if wrong_currency["evaluator"]["inputSha256"] == comparisons["evaluator"]["inputSha256"]:
        raise RuntimeError("A material scope edit reused the old evaluator inputs.")
    page.route("**" + ASSESSMENT, _outage)
    page.locator("#tw-run").click()
    expect(page.locator("#tw-error")).to_have_text("Injected Taiwan evaluator outage")
    expect(page.locator("#tw-result")).to_be_empty()
    expect(page.locator("#tw-download")).to_be_disabled()
    page.unroute("**" + ASSESSMENT, _outage)
    retry = _request(page, lambda: page.locator("#tw-run").click(), company="umc",
                     workflow="fact-reuse", variant="wrong-currency")
    matches(retry, wrong_currency, "Frozen-input retry after Taiwan evaluator outage")
    matches(errors, [], "Taiwan desktop browser errors")
    page.close()


def mobile(browser, url, images):
    page = browser.new_page(
        viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True,
        device_scale_factor=1, accept_downloads=True,
    )
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    _request(page, lambda: page.goto(url), company="tsmc", workflow="regulatory-change", variant="baseline")
    expect(page.locator("#tw-company")).to_be_enabled(timeout=30000)
    page.locator("#tw-language").select_option("zh-Hant")
    expect(page.locator("html")).to_have_attribute("lang", "zh-Hant")
    labels = " ".join(page.locator("#tw-workflow option").all_text_contents())
    if not re.search(r"法規|證據|規範|變更|跨境|比較", labels):
        raise RuntimeError(f"The selector did not switch to Traditional Chinese: {labels}")
    _select(page, "workflow", "cross-border-operation", company="tsmc", workflow="cross-border-operation")
    changed = _select(page, "variant", "uncertain-exemption", company="tsmc",
                      workflow="cross-border-operation", variant="uncertain-exemption")
    result = _request(page, lambda: page.locator("#tw-run").tap(), company="tsmc",
                      workflow="cross-border-operation", variant="uncertain-exemption")
    matches(result, changed, "Exact touchscreen assessment replay")
    matches(_finding(result, JP_NOTICE)["evaluation"], "satisfied", "Accepted hypothetical notice")
    matches(_finding(result, JP_WAIT)["evaluation"], "unresolved", "Disputed shortening")
    deferred = next(item for item in result["alternatives"] if item["id"] == "defer-and-prepare")
    matches(deferred["status"], "ready-within-assessed-scope", "Deferral excludes hypothetical installation")
    matches(next(item for item in deferred["findings"] if item["ruleId"] == JP_WAIT)["evaluation"],
            "not-applicable", "Disputed shortening stays with the installation alternative")
    expect(page.get_by_text(re.compile(r"JASM", re.IGNORECASE)).first).to_be_visible(timeout=15000)
    waiting = page.locator('[data-alternative="install-now"]').get_by_text(re.compile("第9條.*等待期"))
    expect(waiting).to_be_visible(timeout=15000)
    waiting.scroll_into_view_if_needed()
    no_overflow(page, "Taiwan Japanese-operation mobile")
    screenshot(page, images, "taiwan-cross-border-mobile-zh-Hant.png")
    _brief(page, "TSMC", mobile=True)

    comparison = _select(page, "workflow", "fact-reuse", company="tsmc", workflow="fact-reuse")
    matches(_finding(comparison, COMPARABILITY)["evaluation"], "condition-unmet", "TSMC changed GWP method")
    brief = _brief(page, "TSMC", mobile=True)
    _reporting_detail(page, brief, (
        "範疇一溫室氣體排放量",
        "共同確信範圍 · 待補證據",
        "DNV 的 2025 年確信聲明載有特定範圍。",
        "報導期間 · 2024-01-01 – 2024-12-31",
        "報導邊界 · 台積電具營運控制權的範圍",
        "衡量方法 · IPCC AR5 百年全球暖化潛勢",
        "衡量方法 · IPCC AR6 百年全球暖化潛勢",
        "證據類型 · 分析者依公司揭露數值計算",
        "證據類型 · 公司揭露",
    ))
    no_overflow(page, "Taiwan sustainability facts mobile")
    matches(errors, [], "Taiwan mobile browser errors")
    page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", help="Base URL for an already running explorer.")
    parser.add_argument("--screenshots", type=Path)
    args = parser.parse_args()
    server = None
    if args.url is None:
        server = ThreadingHTTPServer(("127.0.0.1", 0), ExplorerHandler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
    base = args.url or f"http://127.0.0.1:{server.server_address[1]}"
    url = base.rstrip("/") if base.rstrip("/").endswith("/taiwan") else f"{base.rstrip('/')}/taiwan"
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN"))
            desktop(browser, url, args.screenshots)
            mobile(browser, url, args.screenshots)
            print(f"Taiwan English desktop and Traditional Chinese mobile checks passed in Chromium {browser.version}.")
            browser.close()
    finally:
        if server is not None:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == "__main__":
    main()
