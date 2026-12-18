"""Fictional registers. Embedded anchors prove nothing about outside custody."""
from . import continuation_examples, objection, service, wire

CASES = {
    "visible": ("1 · Operator file under challenge","1｜本次資料有異議"),
    "removed": ("2 · Inspection rights withdrawn","2｜撤回查閱權"),
    "pending": ("3 · Correction sent","3｜已送出更正"),
    "resolved": ("4 · Order desk accepted","4｜訂單部門確認收到並接受"),
    "reopened": ("5 · New challenge","5｜再次提出異議"),
    "no-access": ("No permission to consult history","無權使用歷史紀錄"),
    "other-scope": ("Correction for different terms","更正適用其他條件"),
    "another": ("Separate objection outstanding","另有未決異議"),
    "unchanged": ("Source still objects","原始異議仍可見"),
    "incomplete": ("Current evidence incomplete","本次證據不足"),
    "broken": ("Missing register entry","登記簿缺一筆"),
    "empty": ("Verified empty register","確認無任何登記"),
}


def example(name):
    wire.need(isinstance(name,str) and name in CASES, "unknown objection example")
    current = continuation_examples.example("missing" if name=="incomplete" else "cleared")
    if name in ("visible","unchanged"):
        # The same two favorable current records are present in all five scenes.
        # Authorized removal simply omits this row. No withdrawn copy in custody.
        alarm = next(r for r in continuation_examples.example("objection")["service"]["attestations"]
                     if r["id"]=="assurance")
        current["service"]["attestations"].append(alarm)
    events = []
    packet = dict(version=objection.FILE,current=current,journal=None)
    if name=="no-access":
        return packet,None
    case = "7"*32
    packet["journal"] = dict(case=case,events=events)
    file = current["service"]
    scope = service.binding(file["mandate"],file["principal"])
    terms = file["principal"]["roles"]["merchant"]
    checkpoint = dict(version=objection.ANCHOR,case=case,
                      order=terms["proposal"]["order"],on=terms["asOf"],through=terms["actionDate"],
                      permit=True,recorder="registry",reviewer="independent",owner="orders")
    subject = wire.sha("a-different-commitment") if name=="other-scope" else scope

    def add(act, target=None, binding=None, ticket="a"*32):
        events.append(dict(seq=len(events)+1,day=checkpoint["on"],actor=checkpoint[objection.ROLES[act]],
                           act=act,ticket=ticket,target=target,binding=binding))

    if name not in ("empty","visible"):
        add("object")
        if name!="removed":
            add("resolve",binding=subject)
            if name!="pending":
                add("accept",target=2,binding=subject)
    if name=="another":
        add("object",ticket="b"*32)
    if name=="reopened":
        add("challenge")
    if name=="broken":
        del events[1]
    checkpoint["digest"] = wire.sha(packet["journal"])
    return packet,checkpoint
