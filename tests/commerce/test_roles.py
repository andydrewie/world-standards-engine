"""Author tests of the internal source-column protocol. The independent key is separate."""
from copy import deepcopy
from unittest import TestCase
from wse.commerce import interface as api, parties, role_examples, wire
from wse.commerce.terminal import brief


class RoleReview(TestCase):
    def read(self, packet):
        snapshot = deepcopy(packet)
        r = api.run("role-review", packet=wire.canonical(packet).decode())
        self.assertEqual(snapshot, packet)
        self.assertFalse(any(r["permissions"].values()))
        self.assertEqual(r["digest"],wire.sha({k:v for k,v in r.items() if k!="digest"}))
        self.assertEqual(r["merchant"]["requestSha256"],wire.sha(packet["merchant"]))
        self.assertEqual(r["merchantHandoff"],r["merchant"]["handoff"])
        return r

    def test_different_roles(self):
        targets = {"human-review":("order","group","future","below"), "hold-proposal":("alert","tenant","minority","tier"),
                   "seek-evidence":("processor","address","correction","shared","new-site","expired")}
        self.assertEqual(set(role_examples.CASES),set(sum(targets.values(),())))
        for outcome,names in targets.items():
            for name in names:
                with self.subTest(example=name):
                    x=api.run("role-example",name=name)
                    r=self.read(x)
                    self.assertEqual(r["handoff"],outcome)
                    self.assertEqual(r,api.run("roles",name=name))
                    for lang in ("en","zh"):
                        self.assertIn(outcome, next(brief("roles",r,lang)))
                    if name=="group":
                        people = {e["field"]:e["party"] for e in x["fields"]}
                        self.assertNotEqual(people["invoice.billTo"], people["sale.buyer"])
                        self.assertNotEqual(people["benefit.recipient"], people["account.user"])
                    if name=="expired":
                        self.assertFalse(r["blocking"] or r["open"])
                        self.assertNotEqual(r["merchantHandoff"],"human-review")

    def test_mistimed_field_and_verification(self):
        x = role_examples.fixture("order")
        name = x["fields"][0]["field"]
        y=deepcopy(x)
        y["fields"][0]["known"]="2026-12-16"
        y["reviews"][0]["binding"]=wire.sha(y["fields"][0])
        a=self.read(y)
        self.assertEqual(a["handoff"],"seek-evidence")
        self.assertIn(name,a["open"])
        self.assertEqual(a["unplacedReviews"],[y["reviews"][0]["id"]])
        a=self.read(role_examples.fixture("future"))
        b=self.read(x)
        self.assertEqual(a["slots"],b["slots"])
        self.assertEqual(a["handoff"],b["handoff"])
        # Even a digest can identify the alternative file to someone who
        # already knows both inputs. This is not a public response.
        self.assertNotEqual(a["digest"],b["digest"])

    def test_no_role_permutations_without_review(self):
        x=role_examples.fixture("order")
        for i,r in enumerate(x["fields"]):
            y = deepcopy(x)
            y["fields"][i]["site"] += "-new"
            a=self.read(y)
            self.assertEqual(a["handoff"],"seek-evidence")
            self.assertEqual(a["open"],[r["field"]])
        for code in ("field","site","known","identity","scope"):
            with self.subTest(code=code),self.assertRaises(ValueError):
                y=deepcopy(x)
                y["fields"][2][code]=""
                self.read(y)

    def test_party_ids_and_unresolved_existing_instruction(self):
        for when in ("2026-12-01", "2026-12-31"):
            x=role_examples.fixture("order")
            x["fields"][0].update(known=when, party="missing")
            with self.assertRaisesRegex(ValueError,"unregistered party"):
                self.read(x)
        # A stop under an exact current record binding is a docket control.
        # Wrong-scope fields cannot clear or establish liability on this order.
        x=role_examples.fixture("alert")
        field=next(r for r in x["fields"] if r["field"]=="work.processor")
        field["scope"]=wire.sha({"unknown":"different revision"})
        for r in x["reviews"]:
            if r["target"]==field["id"]:
                r["binding"]=wire.sha(field)
        s=self.read(x)["slots"]["work.processor"]
        self.assertEqual(s["handoff"],"hold-proposal")
        self.assertEqual(s["blocking"][0]["code"],"internal-stop")
        self.assertEqual(s["open"][0]["code"],"proposal-mismatch")

    def test_same_party_conflicting_places(self):
        x=role_examples.fixture("order")
        row={**x["fields"][0],"site":"S2","id":"additional"}
        x["fields"].append(row)
        x["reviews"].append({**x["reviews"][0],"id":"checked","target":"additional","binding":wire.sha(row)})
        a=self.read(x)
        self.assertEqual(a["blocking"],[row["field"]])
        self.assertEqual(a["handoff"],"hold-proposal")
        # An expired second record no longer contradicts the current site.
        row["through"]="2026-12-14"
        x["reviews"][-1].update(binding=wire.sha(row),through=row["through"])
        self.assertEqual(self.read(x)["handoff"],"human-review")
