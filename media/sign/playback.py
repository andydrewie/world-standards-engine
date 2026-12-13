"""Run the full bilingual player suite with this edition's transcript and ZIP."""
from pathlib import Path
import os
import sys
from playwright.sync_api import BrowserType

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mandarin"))
import playback as tests

if __name__ == "__main__":
    tests.HERE = HERE
    tests.original["VOICE"] = tests.json.loads((HERE / "cues.json").read_text())
    tests.PACKAGE = "sign"
    if "--public" in sys.argv and os.getenv("HTTPS_PROXY"):
        # Playwright's separate APIRequestContext ignores system proxy defaults.
        launch = BrowserType.launch
        def with_proxy(browser_type, **kw):
            return launch(browser_type, proxy={"server": os.environ["HTTPS_PROXY"]}, **kw)
        BrowserType.launch = with_proxy
    tests.main()
