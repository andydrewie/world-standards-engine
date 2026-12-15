"""Same-origin loopback editor. No remote URLs are fetched and no document files are served."""

import argparse
import base64
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import mimetypes
from threading import Lock

from wse import brief, chain, decision, decision_view, route as router, scope, scope_source, scope_xbrl
from apps.treasury import lab
from wse import treasury
from wse.records import canonical, decode_json
from wse.review_errors import ReviewError, message
from .build import UI, asset, revision
from .chooser import assets as chooser_assets

LIMIT = 24 * 1024 * 1024
LOCK = Lock()  # Serialize the processor's process-wide state, not static requests.


def request(route, body):
    if route == "treasury-recheck":
        return lab.receive(body)
    if route == "treasury":
        return treasury.evaluate(body)
    if route == "treasury-lab":
        return lab.request(body)
    if route == "treasury-open":
        return lab.present(body)
    if route == "route":
        return router.evaluate(body)
    if route == "chain":
        if isinstance(body, dict) and "file" in body:
            decision.shape(body, "file")
            return chain.review(chain.unpack(decode_json(base64.b64decode(body["file"], validate=True))))
        return chain.submit(body)
    if route == "decision-open":
        decision.shape(body, "data")
        raw = base64.b64decode(body["data"], validate=True)
        if len(raw) > 16 * 1024 * 1024:
            raise ReviewError(*decision.INVALID)
        verified = decision.reopen(decode_json(raw))
        for result, view in zip(verified["results"], brief.decision_history(verified), strict=True):
            result["brief"] = view
        return verified
    if route == "decision":
        if "draft" not in body:
            return decision.assess(body)  # Original API.
        decision.shape(body, "draft example previous")
        d, example, earlier = body["draft"], body["example"], body["previous"]
        if type(example) is not bool:
            raise ReviewError(*decision.BAD)
        result = decision.assess(d)
        previous = None
        if earlier is not None:
            prior = decision.assess(earlier)
            if earlier["profile"] != d["profile"] or earlier["records"] != d["records"][:len(earlier["records"])]:
                raise ReviewError(*decision.INVALID)
            previous = decision_view.adapt(earlier, prior, example)
        return dict(**result, brief=brief.project(decision_view.adapt(d, result, example), previous))
    if route == "decision-record":
        return decision.record(body)
    if route == "assess":
        scope.shape(body, "draft packet")
        doc = scope.assess(body["draft"], body["packet"])
        if len(canonical(doc)) > 16 * 1024 * 1024:
            raise ReviewError("Archive this review before adding more records.", "請先封存此案後再新增紀錄。")
        return doc
    if route == "export":
        scope.shape(body, "packet n format")
        return {"data": base64.b64encode(scope.export(body["packet"], body["n"], body["format"])).decode()}
    scope.shape(body, "data kind" if route == "extract" else "data")
    raw = base64.b64decode(body["data"], validate=True)
    if route == "extract":
        return scope_source.extract(raw, body["kind"])
    if route == "assertion":
        scope.require(len(raw) <= 145000)
        return scope_xbrl.import_claim(raw)
    if route == "open":
        return scope.reopen(decode_json(raw))
    raise ValueError()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, data, status=200, kind="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'",
        )
        self.end_headers()
        self.wfile.write(data)

    def local(self, post=False):
        host = f"127.0.0.1:{self.server.server_port}"
        return self.headers.get("Host") == host and (
            not post or self.headers.get("Origin") == "http://" + host
        )

    def do_GET(self):
        if not self.local():
            return self.send(b"", 403)
        name, _, query = self.path[1:].partition("?")
        if not name and self.server.start_with_decisions:
            self.send_response(302)
            self.send_header("Location", "/reviews/zh-Hant.html" if "lang=zh-Hant" in query.split("&") else "/reviews/")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            return
        name = name or "index.html"
        if name == "reviews/":
            name += "index.html"
        if name in self.server.chooser:
            return self.send(self.server.chooser[name], kind=mimetypes.guess_type(name)[0])
        try:
            if name in lab.ASSETS:
                path = lab.UI / lab.ASSETS[name]
                return self.send(path.read_bytes(), kind=mimetypes.guess_type(str(path))[0] + "; charset=utf-8")
            if name == "decision-policy.json":
                return self.send(canonical(decision.catalog()))
            if name == "chain-research.json":
                from research.chain.publish import local_data
                try:
                    return self.send(local_data())
                except (ValueError, OSError, IndexError):
                    return self.send(b"", 503)
            if name in ("chain.html", "chain.js", "chain.css", "chain-form.js", "decision.html", "decision.js", "decision.css"):
                data = (UI / name).read_bytes()
            else:
                data = asset(name, self.server.build)
        except FileNotFoundError:
            return self.send(b"", 404)
        self.send(data, kind=mimetypes.guess_type(name)[0] or "application/octet-stream")

    def do_POST(self):
        if (
            not self.local(True)
            or self.headers.get_content_type() != "application/json"
            or not self.path.startswith("/api/")
        ):
            return self.send(b"", 403)
        try:
            length = int(self.headers["Content-Length"])
            if not 0 < length <= LIMIT:
                return self.send(b"", 413)
            if self.path == "/api/route" and length > router.MAX_BYTES:
                return self.send(canonical(router.RouteError("input").response()), 413)
            if self.path == "/api/treasury-recheck":
                try:
                    body = decode_json(self.rfile.read(length).decode("utf-8"))
                except (ValueError, RecursionError):
                    raise treasury.TreasuryError("input") from None
            elif self.path in ("/api/treasury", "/api/treasury-lab", "/api/treasury-open"):
                if length > treasury.LIMIT:
                    return self.send(canonical(treasury.TreasuryError("input").response()), 413)
                body = treasury.read(self.rfile.read(length))
            else:
                raw = self.rfile.read(length)
                body = router.read(raw) if self.path == "/api/route" else decode_json(raw)
            with LOCK:
                data = canonical(request(self.path[5:], body))
        except treasury.TreasuryError as exc:
            return self.send(canonical(exc.response()), 503 if exc.code == "engine" else 400)
        except router.RouteError as exc:
            return self.send(canonical(exc.response()), 503 if exc.code == "engine" else 400)
        except (
            RecursionError,
            ValueError,
            TypeError,
            KeyError,
            IndexError,
            AttributeError,
            RuntimeError,
            OSError,
            OverflowError,
        ) as exc:
            return self.send(canonical(dict(error=message(exc))), 400)
        self.send(data)


def server(port, *, decisions=False):
    http = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    http.build = revision()
    http.start_with_decisions = decisions
    http.chooser = chooser_assets(True, http.build)
    return http


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--port", type=int, default=8765)
    cli.add_argument("--decision", action="store_true", help="Start at the local decision chooser")
    args = cli.parse_args()
    try:
        with server(args.port, decisions=args.decision) as http:
            print(f"Choose a review · 選擇審查 http://127.0.0.1:{http.server_port}/reviews/", flush=True)
            if args.decision:
                print(f"Supplier advance · 供應商預付款 http://127.0.0.1:{http.server_port}/treasury/", flush=True)
                print(f"Decision brief · 決策摘要 http://127.0.0.1:{http.server_port}/chain.html", flush=True)
                print(f"Decision review · 決策審查 http://127.0.0.1:{http.server_port}/decision.html", flush=True)
            print(f"Scope 1 review · 本機審閱 http://127.0.0.1:{http.server_port}/index.html", flush=True)
            http.serve_forever()
    except OSError:
        cli.error("Port unavailable. Use --port 8766. 連接埠無法使用，請改用 --port 8766。")
    except KeyboardInterrupt:
        pass
