"""A maintained register plus a separate intake handoff queue, added after the first failure."""
import hashlib,sys,json,shutil,tempfile,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
from workbook import build,recalculate,output_rows
from reference import inputs,Event,Review

# External attestations, not calculated from labels. All pre-existing disclosed matters get receipts.
prior={"B1":(5,5,"HAND1"),"C2":(6,6,"HAND2"),"B4":(10,10,"HAND3")}
scenarios=[
    ("Missing","U",None,["Q","Q"]),
    ("Matched","L",(29,29,"HAND4"),["N","OK"]),
    ("Reused","L",(5,29,"HAND4"),["QN","Q"]),
    ("NoProof","L",(29,29,None),["QN","Q"]),
    ("Late","L",(29,31,"HAND4"),["QN","Q"]),
]
def extra(book,models):
    models={tag:(ev,rs) for tag,ev,rs in models}
    heading=book.add_format(dict(bg_color='#1A5556',font_color='white',bold=True))
    inp=book.add_format(dict(bg_color='#D9F3FF',font_color='#00388B',locked=False))
    warn=book.add_format(dict(bg_color='#FFD4CE',font_color='#8D2A1B'))
    for name,variant,receipt,ignored in scenarios:
        ev,rs=models[variant]
        grid=book.add_worksheet(name)
        grid.write_row(0,0,"ID Subject Disclosed Cutoff Link AckThrough Reference CompleteAt Unresolved Base Joint".split(),heading)
        grid.set_column(0,10,15)
        grid.freeze_panes(1,2)
        grid.protect()
        grid.conditional_format(1,10,len(rs),10,{'type':'formula','criteria':'=K2<>"OK"','format':warn})
        for x,r in enumerate(rs):
            n=x+2
            for i,col in enumerate("ADIC"):
                grid.write_formula(n-1,i,f'=Review{variant}!{col}{n}',None,'')
            triple=receipt if r.id=='B9' else prior.get(r.id)
            if r.reports:
                grid.write_row(n-1,4,triple or [None]*3,inp)
            col=lambda c:f'Ledger{variant}!${c}$2:${c}${len(ev)+1}'
            matched=lambda kind:f'COUNTIFS({col("A")},E{n},{col("D")},B{n},{col("E")},"{kind}")'
            # A missing, late or reused receipt cannot retire an earlier intake exception.
            tests=[f'F{n}>=D{n}',f'F{n}>=E{n}',f'INT(F{n})=F{n}',f'G{n}<>""',
                   f'COUNTIF($E$2:E{n},E{n})=1',f'COUNTIF($G$2:G{n},G{n})=1',
                   f'{matched("CHANGE")}+{matched("NOTICE")}=1']
            receipt_day='IFERROR(IF(C%d=0,0,IF(AND(%s),F%d,999)),999)'%(n,','.join(tests),n)
            open_count=f'COUNTIFS($B$2:B{n-1},B{n},$C$2:C{n-1},1,$H$2:H{n-1},">"&D{n})' if n>2 else '0'
            joint=f'IFERROR(IF(OR(J{n}="STOP",I{n}=0),J{n},"Q"&IF(J{n}="OK","",J{n})),"STOP")'
            for i,f in enumerate((receipt_day,open_count,f'Review{variant}!T{n}',joint),7):
                grid.write_formula(n-1,i,'='+f,None,'')
        grid.write(len(rs)+2,0,"Q = prior disclosure has no matching timely handoff receipt. 999 = unavailable in this bounded run.")
        grid.write(len(rs)+3,0,"Uppercase synthetic references. Independent custody, authentication and issue matching assumed.")
def read(file,idx):
    with zipfile.ZipFile(file) as z:
        root=ET.fromstring(z.read('xl/worksheets/sheet%d.xml'%idx))
        return {int(c.attrib['r'][1:]):c.findtext('{*}v') for c in root.findall('.//{*}c')
                if c.attrib['r'][0]=='K' and c.find('{*}f') is not None}
def run():
    digest,path=Path("desk.sha256").read_text().strip().split()
    if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=digest:raise ValueError("design drift")
    e,c,labels=inputs()
    add=[Event(29,19,19,"B02.I8","NOTICE",0,0,"DELTA","-","FILEB9"),
         Event(30,23,23,"B02.I8","CLEAR",29,0,"DELTA","-","LEGAL030")]
    r=[Review("B10",20,28,"B02.I8",1000000,0,"BETA","B3",0),
       Review("B11",23,28,"B02.I8",1000000,0,"BETA","B3",0)]
    models=[('U',e,c+r),('L',e+add,c+[r[0]._replace(through=29),r[1]._replace(through=30)])]
    report=[]
    with tempfile.TemporaryDirectory(dir='.') as name:
        d=Path(name).absolute()
        path=d/'Intake.xlsx'
        build(path,models,extra)
        new=recalculate(d,[path])/path.name
        for n,(name,tag,ack,want) in enumerate(scenarios):
            calc=read(new,6+n)
            prior_issues=[r.id for x,r in enumerate(c) if calc.get(x+2)!=labels[r.id]]
            actual=[calc.get(31),calc.get(32)]
            report.append(dict(scenario=name,prior_disagreements=prior_issues,b10_b11=actual,want=want))
            if '--check' in sys.argv and calc!=read(Path('Intake.xlsx'),6+n):
                raise ValueError('Stored queue mismatch')
        print(json.dumps(report,indent=2))
        if any(p['prior_disagreements'] or p['b10_b11']!=p['want'] for p in report):
            raise SystemExit(1)
        if '--write' in sys.argv:
            shutil.copyfile(new,path.name)
            Path('desk.json').write_text(json.dumps(report,indent=2)+'\n')
        if '--check' in sys.argv and report!=json.loads(Path('desk.json').read_text()):
            raise ValueError('Queue mismatch')
if __name__=='__main__':run()
