"""Post-design intake and stale-cache checks. Update only unlocked input ranges in workbook copies."""
import json,re,sys,tempfile,zipfile,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from reference import inputs,Event,Review,replay
from workbook import recalculate,output_rows

def edit(src,dst,updates,clear_cache):
    # Workbook is read-only outside copied test fixtures. Preserve every formula verbatim.
    with zipfile.ZipFile(src) as old, zipfile.ZipFile(dst,'w',compression=zipfile.ZIP_DEFLATED) as new:
        styles=ET.fromstring(old.read('xl/styles.xml')).find('{*}cellXfs')
        for name in old.namelist():
            buf=old.read(name)
            if name in ('xl/worksheets/sheet2.xml','xl/worksheets/sheet3.xml'):
                cells=updates.get(int(name[-5]),{})
                text=buf.decode()
                if not re.search('<sheetProtection',text):
                    raise ValueError('Missing workbook protection')
                for ref,value in cells.items():
                    find=r'<c r="'+ref+r'" s="([0-9]+)"(?: t="n")?(?:/>|><v>[0-9]+</v></c>)'
                    cell=re.search(find,text)
                    if not cell or styles[int(cell[1])].find('{*}protection').get('locked') not in ('false','0'):
                        raise ValueError('Expected unlocked input '+ref)
                    prefix=f'<c r="{ref}" s="{cell[1]}"'
                    if isinstance(value,int): rep=prefix+f' t="n"><v>{value}</v></c>'
                    elif re.fullmatch('[A-Z0-9.-]+',value): rep=prefix+f' t="inlineStr"><is><t>{value}</t></is></c>'
                    else: raise ValueError(value)
                    text=text[:cell.start()]+rep+text[cell.end():]
                if clear_cache:
                    text=re.sub(r'</f><v>[^<]*</v>',r'</f><v/>',text)
                if re.findall('<f .*?</f>',text)!=re.findall('<f .*?</f>',buf.decode()):
                    raise ValueError("Unexpected formula change")
                buf=text.encode()
            new.writestr(name,buf)

def fill(rows,start):
    return {f'{chr(65+x)}{n}':v for n,row in enumerate(rows,start) for x,v in enumerate(row)}

def run():
    digest,filename=Path("handoff.sha256").read_text().strip().split()
    if hashlib.sha256(Path(filename).read_bytes()).hexdigest()!=digest:raise ValueError("design drift")
    events,base,_=inputs()
    add=[Event(29,19,19,"B02.I8","NOTICE",0,0,"DELTA","-","FILEB9"),
         Event(30,23,23,"B02.I8","CLEAR",29,0,"DELTA","-","LEGAL030")]
    bad=[Event(29,19,19,"B02.I8","CHANGE",0,0,"BETA","B5","MAIL029"),
         Event(30,23,23,"B02.I8","CALL",29,0,"BETA","B6","DUAL030")]
    absent=[Review("B10",20,28,"B02.I8",1000000,0,"BETA","B3",0),
            Review("B11",23,28,"B02.I8",1000000,0,"BETA","B3",0)]
    variants=[
        ('unlogged',[],absent,['ESCALATE','ESCALATE']),
        ('logged',add,[absent[0]._replace(through=29),absent[1]._replace(through=30)],['ESCALATE','REFER']),
        ('cross',bad,[Review('A10',23,30,'A01.I8',3499999,1500001,'ALPHA','A1',0)],['REVIEW_DATA'])]
    out=[]
    with tempfile.TemporaryDirectory(dir='.') as dir:
        root=Path(dir).absolute()
        files=[]
        for name,new,rows,labels in variants:
            dst=root/(name+'.xlsx')
            edit(Path('Register.xlsx'),dst,{2:fill(new,30),3:fill(rows,31)},True)
            files.append(dst)
        dest=recalculate(root,files)
        prior=dict(output_rows(Path('Register.xlsx'),3,len(base)))
        for name,new,rows,labels in variants:
            results=dict(output_rows(dest/(name+'.xlsx'),3,len(base)+len(rows)))
            if any(results[id]!=v for id,v in prior.items()):
                raise ValueError('Past results changed')
            for r,label in zip(rows,labels):
                sheet=results[r.id]
                code=replay(events+new,r)[0].code
                if sheet.code!=code:raise ValueError((name,sheet,code))
                out.append(dict(fork=name,id=r.id,desk=label,sheet=sheet.code,direct=code))
        # B11 is an unlocked newly entered request. Increment to one cent over the cap.
        cached=dest/'logged.xlsx'
        stale=root/'stale.xlsx'
        mod={3:{'E32':5_000_001}}
        edit(cached,stale,mod,False)
        raw=dict(output_rows(stale,3,31))['B11'].code
        src=root/'force'
        src.mkdir()
        recompute=src/'refresh.xlsx'
        edit(cached,recompute,mod,True)
        after=recalculate(src,[recompute])
        value=dict(output_rows(after/recompute.name,3,31))['B11'].code
        out.append(dict(fork='stale_cache',id='B11',desk='ESCALATE',raw_cache=raw,recalculated=value))
    print(json.dumps(out,indent=2))
    if '--write' in sys.argv:
        Path('handoff.json').write_text(json.dumps(out,indent=2)+'\n')
    if '--check' in sys.argv and out!=json.loads(Path('handoff.json').read_text()):
        raise ValueError('Output mismatch')

if __name__=='__main__':
    run()
