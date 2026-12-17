"""Synthetic checks on provision from an earlier reservation. No real accounts."""
from . import continuation, service_examples, wire

CASES = {
    "withdrawn":("New launches disabled","已停用新啟動權限"),
    "continuing":("Earlier allocation continues","原分配仍在持續"),
    "attached":("Admitted without a new launch","沒有新啟動，卻已轉入"),
    "cleared":("Every admission path checked","已查所有分配途徑"),
    "quiet":("Quiet endpoints only","只查起訖狀態"),
    "missing":("No coverage of transfers","缺少移轉紀錄"),
    "last":("Closing appears impossible","期末紀錄有矛盾"),
    "permission-only":("Eligible but never served","具啟動資格，未獲分配"),
    "separate":("Outside contractual right","他方有合約權利"),
    "origin":("Attestors used the same register","兩份意見依據同一清冊"),
    "delayed":("Confirmation arrives after cutoff","佐證於截止後抵達"),
    "limited":("No permission to inspect","未獲准查閱"),
    "objection":("Earlier objection still stands","先前異議未決"),
}


def example(name):
    wire.need(isinstance(name,str) and name in CASES,"unknown capacity case")
    base = "idle-right" if name=="separate" else "off-contract" if name=="objection" else "permitted"
    packet = service_examples.example(base)
    records = packet["attestations"]
    packet["attestations"]=[r for r in records if r["topic"]!="service" or name=="objection"]
    rows = []
    for r in records:
        if r["topic"]!="service":
            continue
        row = {k:r[k] for k in continuation.DEFINITION}
        row.update(id="coverage-"+r["role"],roots=["allocation-"+r["role"]],
                   launchAccess="absent",opening="absent",launches="absent",
                   attachments="absent",other="absent",closing="unknown")
        if name=="withdrawn":
            row.update(opening="unknown",launches="unknown",attachments="unknown",other="unknown")
        elif name=="quiet":
            row.update(launches="unknown",attachments="unknown",other="unknown",closing="absent")
        elif name=="continuing":
            row.update(opening="present",closing="present")
        elif name=="attached":
            row.update(attachments="present",closing="absent")
        elif name=="permission-only":
            row.update(launchAccess="present")
        elif name=="origin":
            row.update(roots=["shared-register"])
        elif r["role"]=="reviewer":
            if name=="missing":
                row.update(other="unknown")
            elif name=="last":
                row.update(closing="present")
            elif name=="delayed":
                row.update(known="2026-12-16")
            elif name=="limited":
                row.update(access="private")
        rows.append(row)
    return dict(version=continuation.FILE,service=packet,observations=rows)
