"""Local HTTP bridge. The CLI and HTTP handler call the same service."""

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from jsonschema.exceptions import ValidationError

from wse.records import ROOT, canonical, decode_json, load
from wse.service import EngineUnavailable, list_domains, list_scenarios, run_scenario

ASSETS = Path(__file__).parent
FILES = {
    "/change": ("change.html", "text/html; charset=utf-8"),
    "/change.js": ("change.js", "text/javascript; charset=utf-8"),
    "/change.css": ("change.css", "text/css; charset=utf-8"),
    "/": ("index.html", "text/html; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/taiwan": ("taiwan.html", "text/html; charset=utf-8"),
    "/taiwan.js": ("taiwan.js", "text/javascript; charset=utf-8"),
    "/taiwan.css": ("taiwan.css", "text/css; charset=utf-8"),
}


class ExplorerHandler(BaseHTTPRequestHandler):
    def respond(self, status, content_type, data):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'")
        try:
            self.end_headers()
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            return

    def json(self, status, obj):
        self.respond(status, "application/json; charset=utf-8", canonical(obj))

    def do_GET(self):
        if self.path == "/api/taiwan/meta":
            from wse.taiwan import metadata
            self.json(200, metadata())
        elif self.path == "/api/meta":
            scenarios = [
                {key: value for key, value in scenario.items() if key not in {"alternatives", "policy"}}
                for scenario in list_scenarios()
            ]
            self.json(200, {
                "scenarios": scenarios, "domains": list_domains(),
                "profiles": load(ROOT / "catalog/rule-packs.json")["profiles"],
            })
        elif self.path in FILES:
            name, content_type = FILES[self.path]
            path = ASSETS / name
            if not path.is_file():
                self.json(404, {"error": "Asset unavailable"})
                return
            self.respond(200, content_type, path.read_bytes())
        else:
            self.json(404, {"error": "Unknown path"})

    def do_POST(self):
        if self.path not in {"/api/assess", "/api/taiwan/assess", "/api/change", "/api/change/xbrl"}:
            self.json(404, {"error": "Unknown path"})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 8192:
                raise ValueError("Invalid request size")
            body = decode_json(self.rfile.read(size))
            if self.path in {"/api/change", "/api/change/xbrl"}:
                from wse.change import assess
                from wse.change_export import brief, xbrl_zip
                if self.path.endswith("/xbrl"):
                    if not isinstance(body, dict) or set(body) != {"decisionId", "request"}:
                        raise ValueError("Supply a change request and its original decision ID")
                    result = assess(body["request"])
                    if body["decisionId"] != result["decisionId"]:
                        self.json(409, {"error": "The evidence changed. Reassess before exporting."})
                        return
                    self.respond(200, "application/zip", xbrl_zip(result))
                else:
                    result = assess(body)
                    self.json(200, {**result, "briefs": {lang: brief(result, lang) for lang in ("en", "zh-Hant")}})
                return
            if self.path == "/api/taiwan/assess":
                from wse.taiwan import assess, decision_brief
                if not isinstance(body, dict):
                    raise ValueError("Expected a Taiwan decision request")
                if set(body) - {"companyId", "workflowId", "overrides", "variant", "actionDate", "knowledgeDate"}:
                    raise ValueError("Unsupported Taiwan decision field")
                options = body.get("overrides", {})
                if not isinstance(options, dict):
                    raise ValueError("Expected overrides object")
                options = {**options, **{key: body[key] for key in ("variant", "actionDate", "knowledgeDate") if key in body}}
                result = assess(body["companyId"], body["workflowId"], options)
                self.json(200, {**result, "briefs": {lang: decision_brief(result, lang) for lang in ("en", "zh-Hant")}})
                return
            if not isinstance(body, dict) or not isinstance(body.get("scenarioId"), str):
                raise ValueError("Expected a scenario ID")
            if not isinstance(body.get("overrides", {}), dict):
                raise ValueError("Expected overrides object")
            self.json(200, run_scenario(body["scenarioId"], body.get("overrides")))
        except (KeyError, TypeError, ValueError, ValidationError) as exc:
            self.json(400, {"error": str(exc)})
        except OSError:
            self.json(503, {"error": "Evidence package unavailable"})
        except EngineUnavailable as exc:
            self.json(503, {"error": str(exc)})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=3000, type=int)
    args = parser.parse_args()
    with ThreadingHTTPServer((args.host, args.port), ExplorerHandler) as server:
        print(f"Serving World Standards Engine on {args.host}:{args.port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
