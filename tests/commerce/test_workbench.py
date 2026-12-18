"""Loopback contract and display safety. Run from the repository root."""
import json
import http.client as http
from pathlib import Path
from threading import Thread
import unittest

from apps.commerce import archive, presentation
from wse.commerce import interface, server, wire


class Workbench(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.service = server.Local()
        cls.thread = Thread(target=cls.service.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.service.shutdown()
        cls.service.server_close()
        cls.thread.join(5)

    def web(self, obj=None, *, path="/review", omit=(), extra=None, method="POST", status=200):
        s = self.service
        h = {"Host":s.authority, "Content-Type":"application/json",
             "Origin":"http://"+s.authority, "X-WSE-Review":s.token}
        h.update(extra or {})
        conn = http.HTTPConnection(*s.server_address, timeout=30)
        try:
            conn.putrequest(method, path, skip_host=True)
            for k, v in h.items():
                if k not in omit:
                    for t in v if type(v) is list else [v]:
                        conn.putheader(k, t)
            body = obj if type(obj) is bytes else wire.canonical(obj)
            if method == "POST" and 'Content-Length' not in h and 'Content-Length' not in omit:
                conn.putheader("Content-Length", str(len(body)))
            # Unframed bytes after a GET can reset the socket as the server closes it.
            conn.endheaders(body if method == "POST" else None)
            r = conn.getresponse()
            data = r.read()
            self.assertEqual(r.status, status, data[:200])
            self.assertIn("no-store", r.getheader("Cache-Control"))
            self.assertIn("frame-ancestors 'none'",r.getheader("Content-Security-Policy"))
            self.assertEqual(r.getheader("Referrer-Policy"),"no-referrer")
            if status != 200:
                failure = json.loads(data)
                self.assertIsNone(failure["decision"])
                self.assertFalse(any(failure["permissions"].values()))
                self.assertNotIn(b"private-label-123", data)
                self.assertNotIn(s.token.encode(), data)
            return data
        finally:
            conn.close()

    def test_local_origin_contract(self):
        for path,lang in [("/", "en"),("/index.html","en"),("/zh-Hant.html","zh-Hant")]:
            page = self.web(path=path, method="GET")
            self.assertIn(('lang="'+lang+'"').encode(), page)
            self.assertIn(self.service.token.encode(), page)
            self.assertNotIn(b"<script src=", page)
        self.web(method="GET",path="/review",status=404)
        self.web(method="GET",path="/review?data=private-label-123",status=404)
        for name in ("Host","Origin","X-WSE-Review"):
            self.web(omit=[name],status=403)
            self.web(extra={name:"different"},status=403)
            self.web(extra={name:[self.service.authority,self.service.authority]},status=403)
        self.web(extra={"Content-Type":"text/plain"},status=415)
        self.web(extra={"Transfer-Encoding":"identity"},status=415)
        self.web(extra={"Content-Length":str(server.MAX+1)},status=413)
        self.web(extra={"Content-Length":["4","4"]},status=413)
        self.web(omit=["Content-Length"],status=413)
        self.web(path="/review?",status=403)

    def test_reject_unsafe_inputs(self):
        for bad in (b"{", b"\xfe", b'{"op":"list","args":{},"args":{}}', b'{"op":1.0,"args":{}}',
                    [],{}, {"op":"list","args":{"op":"list"}}, {"op":"read","args":{"path":"private-label-123"}},
                    {"op":"list","args":{"secret":"private-label-123"}}, {"op":"demo","args":{"name":False}},
                    {"op":"example","args":{"name":"../../path"}},
                    {"op":"joint","args":{"name":"overlap","details":1}},
                    {"op":"map","args":{"date":"2025-04-01","lane":None,"status":None,"party":[],"since":None}}):
            with self.subTest(bad=bad):
                self.web(bad,status=422)
        for s in ('{"n":1,"n":2}',"true","-1","null","[]","1.0","1e9999","NaN",
                  '{"n":9007199254740993}', '{"n":"\\ud801"}', '{"constructor":true}',
                  '{"n":"private-label-123"}'):
            self.web(dict(op="evaluate", args={"packet":s}), status=422)
        self.web(dict(op="history",args={"date":"2028-01-01","actor":"exporter","mode":"A","since":None}), status=422)

    def test_displayed_multiline_register_roundtrip(self):
        args={field:json.dumps(interface.run("sequence-"+key,name="gap"),indent=2)
              for field,key in (("packet","example"),("register","register"))}
        got=self.web(dict(op="reconcile",args=args))
        self.assertEqual(got,wire.canonical(interface.run("sequence",name="gap")))
        self.web(dict(op="reconcile",args={**args,"register":'["bad\\nmember"]'}),status=422)
        self.web(dict(op="reconcile",args={**args,"register":'{"x":1,"x":2}'}),status=422)

    def test_roundtrip_display(self):
        ops = [
            ("list",{}), ("roles",dict(name="alert")), ("demo",dict(name="export")), ("pair",dict(name="changed-user")),
            ("joint",dict(name="overlap",details=False)), ("option",dict(name="receipt",baseline="C")),
            ("history",dict(date="2025-04-09",actor="exporter",mode="A",since=None)),
            ("notice",dict(name="sent",date="2026-12-15",actor="distributor")),
            ("map",dict(date="2025-04-09",lane=None,status=None,party=None,since=None))]
        book = archive.Archive()
        for op,args in ops:
            expected = wire.canonical(interface.run(op,**args))
            got = self.web(dict(op=op,args=args))
            self.assertEqual(got, expected)
            book.add(op,args,json.loads(got))
        db = json.loads(book.data())
        for key, ref in db["index"].items():
            op,args = json.loads(key)
            self.assertEqual(wire.canonical(archive.restore(db,ref)),self.web(dict(op=op,args=args)))

    def test_book_atoms(self):
        book = archive.Archive()
        for val in (True,1,False,0,[],{},[None],"☘","𠮷",None):
            k=book.store(val)
            self.assertEqual(wire.canonical(archive.restore(json.loads(book.data()), k)),wire.canonical(val))
        with self.assertRaises(ValueError):
            book.store(9_007_199_254_740_992)
        for lang in ("en","zh"):
            edition=presentation.page(lang=lang,book="QUJDRA==")
            self.assertNotIn(self.service.token.encode(),edition)
            self.assertIn(b"connect-src &#x27;none&#x27;",edition)

    def test_pair_receipt(self):
        for c in interface.catalog()["cases"]:
            if c["previous"]:
                a,b = interface.library.sample_pair(c["id"])
                self.assertEqual(a,interface.run("example",name=c["previous"]))
                self.assertEqual(b,interface.run("example",name=c["id"]))
