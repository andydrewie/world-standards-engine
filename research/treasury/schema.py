"""Generate a closed JSON envelope from the same input field declarations as the evaluator."""
import argparse
import json
from jsonschema import Draft202012Validator

from wse import atlas, atlas_advance as advance, treasury as t, treasury_party as p
from wse import treasury_capital as c, treasury_recheck as receiver, route
from wse.records import ROOT

OUT = ROOT / 'docs/treasury-v1.json'


def ref(name):
    return {"$ref": "#/$defs/" + name}


def const(value):
    return {"const": value}


def enum(values):
    return {"enum": list(values)}


def closed(fields, optional=()):
    return {"type": "object", "properties": fields, "required": [k for k in fields if k not in optional],
            "additionalProperties": False}


def strings(keys, spec=None):
    return dict.fromkeys(keys.split(), spec or ref("text"))


def maybe(spec):
    return {"anyOf": [spec, {"type": "null"}]}


def array(item, minimum=0, maximum=None):
    constraints = {"maxItems": maximum} if maximum is not None else {}
    return {"type": "array", "items": item, "minItems": minimum, **constraints}


def integer(maximum=c.MAX_SAFE, minimum=0):
    return {"type": "integer", "minimum": minimum, "maximum": maximum}


def schema():
    uid, text, day, sha = (ref(n) for n in ('id', 'text', 'date', 'digest'))
    boolean, cents = {"type":"boolean"}, integer(t.MAX_CENTS)
    labels, pair = array(text), array(text, 2, 2)
    d = {
        "text": {"type": "string", "minLength": 1},
        "id": {"type": "string", "pattern": "^[a-z][a-z0-9]*(-[a-z0-9]+)*$", "maxLength": 64, "not":const("na")},
        "code": {"type": "string", "pattern": "^[a-z0-9][a-z0-9.-]{0,63}$", "not":const("na")},
        "date": {"type":"string","format":"date","pattern":r"^\d{4}-\d{2}-\d{2}$"},
        "digest": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
        "permissions": closed(dict.fromkeys(route.PERMISSIONS, const(False))),
        "handoff": enum([*route.STEPS.values(), "reassess"]),
        "status": enum(route.STEPS),
        "labels": pair,
    }
    exposure = dict(advanceMinor=integer(t.MAX_CENTS, 1), existingMinor=maybe(cents),
                    limitMinor=maybe(cents), currency=const("USD"), claimedGuaranteeMinor=cents, guaranteeRef=maybe(text))
    d["exposure"] = closed(exposure)
    d["snapshot"] = closed(dict(recordedOn=day, exposure=ref("exposure"), **dict.fromkeys(advance.DETAILS, text)))
    d["intent"] = closed(dict(
        **strings("purpose objective version owner authorityRef affected preference reconsiderWhen"),
        declaredOn=day, values=array(text,1), dependencies=array(closed(strings("supplier kind resource ref")))))
    d["context"] = closed(dict(proposal=const("Illustrative advance for order 42"), entity=const("Example Buyer"),
                               site=const("Procurement office"), period=const("December 2026"),
                               actionDate=day, advances=array(ref("snapshot"),1,64), intent=ref("intent")), ("intent",))
    d["record"] = closed(dict(**strings("key ref reviewer entity site period"), scope=sha, recorded=day,
                              lane=enum(["scope","evidence"]), state=enum(atlas.STATES), validThrough=day),
                         ("validThrough",))
    d["record"].update({"if": {"properties": {"lane": const("evidence"), "state": const("yes")}},
                        "then": {"required": ["validThrough"]}, "else": {"not":{"required": ["validThrough"]}}})
    d["packet"] = closed(dict(schema=const(advance.SCHEMA), context=ref("context"),
                              sources=array(closed(dict(id=text, edition=text, sha256=sha)),1),
                              records=array(ref("record"),0,1024)))
    d["nativeRequest"] = closed(dict(version=const(route.REQUEST), cutoff=day, previous=day,
                                     expectedPacketSha256=sha, expectedWorkflow=const("advance"), packet=ref("packet")),
                                ("previous", "expectedPacketSha256", "expectedWorkflow"))
    d["partyTerms"] = closed(dict(**dict.fromkeys(p._TERMS, uid), snapshotOn=day, currency={"type":"string","pattern":"^[A-Z]{3}$"},
                                  advanceMinor=integer(c.MAX_SAFE,1)))
    kinds = {"terms":ref("partyTerms"), "currency":{"type":"string","pattern":"^[A-Z]{3}$"}, "id":uid,
             "owners":array(uid,0,32), "limit":maybe(integer()), "optional":maybe(uid)}
    party = dict(policy=const(p.POLICY))
    for group, fields in p._FIELDS.items():
        d["party."+group] = closed(dict(ref=uid, recordedOn=day, validFrom=day, validThrough=day, withdrawnOn=maybe(day),
                                        **{k: enum(v) if isinstance(v, tuple) else kinds[v] for k,v in fields.items()}))
        party[group] = array(ref("party."+group),0,128)
    d["party"] = closed(party)
    capital = dict(policy=const(c.POLICY))
    for group, fields in c.FIELDS.items():
        record = dict(ref=uid,recordedOn=day,validFrom=day,validThrough=day,
                      state=enum(["current","missing","conflict","withdrawn"]))
        for key,kind in fields.items():
            record[key] = maybe(uid if kind is str else boolean if kind is bool else
                                integer(kind) if type(kind) is int else enum(kind))
        d["capital."+group] = closed(record)
        capital[group] = ref("capital."+group)
    d["capital"] = closed(capital)
    stamp = dict(**strings("ref reviewer reason",ref("code")),recordedOn=day)
    d["dossier"] = closed(dict(**stamp, previousSha256=maybe(sha),subjectSha256=sha,
                               party=ref("party"),capital=ref("capital")))
    d["request"] = closed(dict(version=const(t.REQUEST), profile=const(t.PROFILE), request=ref("nativeRequest"),
                               dossiers=array(ref("dossier"),0,64), register=closed(dict(
                                   ref=ref("code"),state=enum(receiver.STATES),expectedSha256=sha))))
    d["statement"] = closed(dict(version=const(receiver.REGISTER),profile=text,custodian=ref("code"),ref=ref("code"),
                                 fileSha256=sha, subjectSha256=sha, actionDate=day, checkedOn=day,state=enum(receiver.STATES)))
    d["calculation"] = closed(dict.fromkeys(t.MODULES, sha))
    guard = dict(ruleSemantics=const("treasury-handoff/1"),targetLockSha256=sha,binarySha256=sha)
    d["buyerCheck"] = closed(dict(id=text,state=enum(["block","open","supported"]),clause=text,refs=labels,
                                  **strings("owner title reason nextStep", ref("labels"))))
    d["matter"] = closed(dict(need=text, owner=pair, request=pair,
                              reasons=array(closed(dict(id=text, state=enum(["block","open"]),
                                                        clause=text,refs=labels,pointer=text), ("pointer",)),1)))
    common = dict(handoff=ref("handoff"), historicalOnly=boolean, blocking=labels, open=labels, manualSources=labels,
                  owner=pair,nextStep=pair,cutoff=day,actionDate=day,digest=sha,requestSha256=sha,
                  permissions=ref("permissions"))
    d["nativeResult"] = closed(dict(**common, version=const(route.RESULT),workflow=const("advance"),status=ref("status"),
                                    packetSha256=sha,excludedLater=integer(),
                                    native={"type":"object","required":["schema","executionAuthorized","advanceReview"],
                                            "properties":{"schema":const("wse-source-result/3"),
                                                          "executionAuthorized":const(False)}}))
    result = dict(**common,fileSha256=sha,staleReasons=labels)
    d["result"] = closed(dict(**result, version=const(t.RESULT), profile=const(t.PROFILE),workflow=const("treasury"),
                              status=ref("status"),excludedLater=integer(),base=ref("nativeResult"),
                              checks=array(ref("buyerCheck"),1),reviewedFiles=array(closed(dict(**stamp,sha256=sha))),
                              buyerFile=maybe(text),visibleSha256=sha,
                              followUp=closed(dict(historicalOnly=boolean,matters=array(ref("matter")))),
                              execution=closed(dict(**guard,buyerModules=ref("calculation"))),
                              exposure=closed(dict(**exposure,grossMinor=maybe(integer()),lowerBoundMinor=integer(),
                                                   limitStatus=enum(["within","exceeded","unknown"]),
                                                   minimumExcessMinor=maybe(integer()),guaranteeCreditedMinor=const(0)))))
    d["recheck"] = closed(dict(**result,version=const(receiver.RESULT),savedHandoff=ref("handoff"),savedStatus=ref("status"),
                              savedResultSha256=sha,statementSha256=maybe(sha),reviewedOn=day,
                              savedPayment=closed(dict(**strings("beneficiaryId accountToken instructionRef"),
                                                       recordedOn=day,currency=const("USD"),advanceMinor=integer(t.MAX_CENTS,1),
                                                       grossMinor=maybe(integer()),limitMinor=maybe(cents),
                                                       minimumExcessMinor=maybe(integer()))),
                              execution=closed(dict(**guard,comparisonSha256=sha))))
    for kind in ("result","recheck"):
        d[kind].update({"if":{"properties":{"historicalOnly":const(True)}},
                        "then":{"properties":{"handoff":const("reassess"),"staleReasons":array(text,1)}},
                        "else":{"properties":{"handoff":{"not":const("reassess")},"staleReasons":array(text,0,0)}}})
    d["error"] = closed(dict(version=const("treasury-error/1"),error=enum(t.ERRORS),message=pair))
    return {"$schema":"https://json-schema.org/draft/2020-12/schema",
            "title":"Fictional supplier advance review, version 1",
            "description":"Structural envelopes. Only the native evaluator checks pinned sources, integer encoding, dates, revision links, scopes, identities, amounts and the complete result. See TREASURY.md.",
            "oneOf":[ref(k) for k in ("request","result","statement","recheck","error")],"$defs":d}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data=schema()
    Draft202012Validator.check_schema(data)
    content=json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True)+"\n"
    if args.check:
        if OUT.read_text() != content:
            parser.error("Rebuild with python -m research.treasury.schema")
    else:
        OUT.write_text(content)
