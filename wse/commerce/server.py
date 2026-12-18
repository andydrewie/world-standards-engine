"""Single-workstation demonstration. Local synthetic examples only. No uploads to third parties."""
from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import hmac
import json
import secrets
from threading import BoundedSemaphore

from apps.commerce.presentation import page
from . import interface, wire, kernel

# A request may carry two separate 2 MB JSON records as strings plus escaping.
MAX = wire.MAX_BYTES * 4 + 256_000


def request(data):
    try:
        body = json.loads(data.decode("utf-8"), object_pairs_hook=wire._object, parse_float=wire._bad_number,
                          parse_constant=wire._bad_number)
    except (UnicodeError, RecursionError, json.JSONDecodeError):
        raise ValueError("expected a UTF-8 request") from None
    wire.exact(body, ("op","args"), "local request")
    op,args = body["op"],body["args"]
    wire.need(type(op) is str and len(op)<=30 and type(args) is dict and len(args)<=10,
              "invalid request")
    wire.need("op" not in args, "unexpected operation argument")
    # Raw JSON strings are parsed again in the protocol before engine use.
    wire.clean({k:v for k,v in args.items() if k not in ("packet","before","draft","resolution","report","register")})
    return wire.canonical(interface.run(op,**args))


class Review(BaseHTTPRequestHandler):
    server_version = "WSE/1"
    sys_version = ""
    timeout = 12

    def log_message(self,*args):
        # Do not log input text or paths, even for unsuccessful requests.
        pass

    def _send(self, status, value, mime="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", mime+"; charset=utf-8")
        self.send_header("Content-Length", str(len(value)))
        self.send_header("Cache-Control","no-store, max-age=0")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Content-Security-Policy","frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("Permissions-Policy","camera=(), microphone=(), geolocation=(), payment=()")
        self.send_header("Cross-Origin-Resource-Policy","same-origin")
        self.send_header("Connection","close")
        self.end_headers()
        self.close_connection=True
        if self.command!="HEAD":
            self.wfile.write(value)

    def reject(self,status=403,message="Request refused"):
        self._send(status,wire.canonical({"error":message,"decision":None,"permissions":interface.ecosystem.DENIED}))

    def _host(self):
        return self.headers.get_all("Host")==[self.server.authority]

    def do_GET(self):
        if not self._host():
            return self.reject()
        if self.path not in ("/","/index.html","/zh-Hant.html"):
            return self.reject(404)
        self._send(200,self.server.pages[self.path=="/zh-Hant.html"],"text/html")

    do_HEAD=do_GET

    def do_POST(self):
        if not self._host() or self.path!="/review" or self.headers.get_all("Origin")!=["http://"+self.server.authority]:
            return self.reject()
        sent=self.headers.get_all("X-WSE-Review") or []
        if len(sent)!=1 or not sent[0].isascii() or not hmac.compare_digest(sent[0],self.server.token):
            return self.reject()
        if self.headers.get_all("Content-Type")!=["application/json"] or self.headers.get_all("Transfer-Encoding"):
            return self.reject(415)
        length=self.headers.get_all("Content-Length") or []
        if (len(length)!=1 or not length[0].isascii() or not length[0].isdecimal() or
                len(length[0])>8 or not 0<int(length[0])<=MAX):
            return self.reject(413)
        try:
            raw=self.rfile.read(int(length[0]))
            wire.need(len(raw)==int(length[0]),"incomplete input")
            with self.server.capacity:
                data=request(raw)
        except (ValueError,RecursionError,UnicodeError,OverflowError) as err:
            return self.reject(422,str(err)[:300] if type(err) is ValueError else "Invalid input encoding or shape")
        except (OSError,kernel.KernelUnavailable):
            return self.reject(503,"Local evidence or kernel unavailable. Check the source bundle and build.")
        except Exception:
            return self.reject(500,"Unable to complete this review. No decision was returned.")
        self._send(200,data)


class Local(ThreadingHTTPServer):
    """Up to three concurrent requests for one workstation. No credential vault, no exposed cross-origin service."""
    allow_reuse_address = False

    def __init__(self,port=0):
        wire.integer(port,"port",0,65535)
        self.capacity=BoundedSemaphore(3)
        self.token=secrets.token_urlsafe(32)
        self.pages=[page(token=self.token,lang=lang) for lang in ("en","zh")]
        super().__init__(("127.0.0.1",port),Review)
        self.authority=f"127.0.0.1:{self.server_port}"

    def get_request(self):
        conn, address=super().get_request()
        conn.settimeout(12)
        return conn,address

    def handle_error(self,*args):
        # Browser disconnects must not print private request material.
        pass


def serve(port):
    with Local(port) as local:
        print("Private WSE review · synthetic data only · http://"+local.authority+"/",flush=True)
        local.serve_forever()
