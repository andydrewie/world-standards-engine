"""Build real protected workbook, force full Calc recalculation and read back cached results."""
from pathlib import Path
import csv, os, platform, sys, json, zipfile, tempfile, subprocess, shutil, xml.etree.ElementTree as ET
from hashlib import sha256
import xlsxwriter
from reference import inputs, probes, replay, comparisons, Result

CAP=64
HEADERS = ['Ticket Known Effective Subject Event Ref Cents Payee Bank Proof RowValid LinkValid NetUsed NoticeΔ RouteΔ LastRight LastBank Bad'.split(),
           'ID Day Through Subject AskCents ClaimedUsed Payee Bank Declares Controls Face Used Room Notices Changes Entitled Verified Account Codes Referral'.split()]

def build(file,testsets,extra=None):
    book=xlsxwriter.Workbook(file,{'in_memory':True,'strings_to_urls':False,'strings_to_formulas':False})
    header=book.add_format(dict(bg_color='#164A50',font_color='#FFFFFF',bold=True,align='center'))
    inputfmt=book.add_format(dict(font_color='#00388B',bg_color='#EDF6FF'))
    entrystyle=book.add_format(dict(font_color='#00388B',bg_color='#D9F3FF',locked=False))
    calc=book.add_format(dict(font_color='#12313E'))
    bad=book.add_format(dict(bg_color='#FFD4CE',font_color='#8D2A1B',bold=True))
    good=book.add_format(dict(bg_color='#DCFAEE',font_color='#10423B',bold=True))
    cover=book.add_worksheet('Readme')
    cover.set_column(0,0,124)
    for i,line in enumerate([
        'Treasury review register     /     Controlled example v1     /     USD cents     /     November 2026',
        'Synthetic discretionary instalments. No approval, payment authority, credit decision or legal conclusion.',
        'Review against independently controlled receipt count. Use only complete authorized source exports. Log exceptions separately.',
        'Append inputs in blue up to row 65. Keep one ledger order. New batches require independent counts and version review.',
        'Proof IDs represent custodial evidence held elsewhere. Never treat a typed string or protected sheet as authentication.',
        'Subject includes seller and bill. Ref names one earlier register ticket. Values use cents and receipt days in the stated month.',
        'Every proposal replaces the previous candidate. Only externally verified events consume or restore headroom.',
        'OK means these checks alone permit human consideration. Other codes require escalation. STOP means data integrity failed.',
        'B = balance mismatch     L = above cap     N = assignment question     C = open routing alert',
        'P = payee differs     A = bank and person pair differs     D = new issue disclosed by applicant',
        'Review declared issues independently. Current exercise ends before a new filing for an issue outside the register.',
        'Use a fully recalculating spreadsheet with MAXIFS, SUMIFS, COUNTIFS and INDEX. Independently check locked formulas.',
        'This is a bounded exercise. It has no protection against collusion, overwritten sources, stale releases or missing certifications.',
    ]):
        cover.write(i,0,line,header if i==0 else calc)
        cover.set_row(i,26)
    cover.protect()
    count=0
    for tag,events,reviews in testsets:
        source='Ledger'+tag
        primary=(tag=='')
        limit=CAP if primary else max(len(events),1)
        last=1+limit
        for idx,(name,data,size,first) in enumerate([(source,events,limit,10),('Review'+tag,reviews,CAP if primary else len(reviews),9)]):
            sheet=book.add_worksheet(name)
            sheet.write_row(0,0,HEADERS[idx],header)
            sheet.freeze_panes(1,4)
            sheet.hide_gridlines(2)
            sheet.set_row(0,24)
            sheet.set_column(0,len(HEADERS[idx])-1,14)
            sheet.set_column(0,2,11)
            sheet.set_column(first,len(HEADERS[idx])-1,14)
            sheet.protect('',{'autofilter':True,'select_locked_cells':True,'select_unlocked_cells':True})
            sheet.autofilter(0,0,size,len(HEADERS[idx])-1)
            if idx==0:
                sheet.data_validation(1,4,size,4,dict(validate='list',source='OPEN DRAW MEMO RESTORE CORRECT NOTICE CLEAR CHANGE CALL CANCEL RIGHT'.split()))
                sheet.conditional_format(1,17,size,17,{'type':'cell','criteria':'>','value':0,'format':bad})
            else:
                sheet.data_validation(1,8,size,8,dict(validate='integer',criteria='between',minimum=0,maximum=1))
                sheet.conditional_format(1,19,size,19,{'type':'formula','criteria':'=AND($A2<>"",$T2<>"OK")','format':bad})
                sheet.conditional_format(1,19,size,19,{'type':'formula','criteria':'=AND($A2<>"",$T2="OK")','format':good})
            for x in range(size):
                row=x+2
                if x<len(data):
                    sheet.write_row(x+1,0,data[x],inputfmt)
                else:
                    for col in range(first): sheet.write_blank(x+1,col,None,entrystyle)
                forms=ledger_formulas(row) if idx==0 else review_formulas(row,source,last)
                for col,f in enumerate(forms,first):
                    # Never embed the reference decisions or the analyst's handwritten answers.
                    formula=f'=IF(A{row}="","",{f})'
                    sheet.write_formula(x+1,col,formula,calc,'')
                    count+=1
    if extra is not None:
        extra(book,testsets)
    book.close()
    return count

def ledger_formulas(r):
    # Excel functions calculate by register prefix, independently of Python replay.
    def ran(c):return f'${c}$2:${c}{r}'
    kind=lambda names:'OR('+','.join(f'E{r}="{k}"' for k in names.split())+')'
    monetary=kind('OPEN DRAW RESTORE CORRECT MEMO')
    aligned=kind('OPEN CALL CHANGE CANCEL')
    personal=kind('NOTICE RIGHT CLEAR')
    rollback=kind('RESTORE CORRECT')
    action=kind('CLEAR CALL CANCEL')
    allowed=kind('OPEN DRAW MEMO RESTORE CORRECT NOTICE CLEAR CHANGE CALL CANCEL RIGHT')
    g=f'G{r}'
    a,b,c,d,e,f,h,i,j=(f'{col}{r}' for col in 'ABCDEFHIJ')
    controls=[f'COUNT(A{r}:C{r},F{r}:G{r})=5',f'COUNTA(A{r}:J{r})=10',f'{a}=ROW()-1',
        f'{b}>=1',f'{b}<=30',f'{c}>=1',f'{c}<={b}',f'INT({b})={b}',f'INT({c})={c}',
        f'COUNTIF({ran("J")},{j})=1',f'COUNTIFS({ran("D")},{d},{ran("E")},"OPEN")=1',
        allowed, f'IF({monetary},AND({g}>0,{g}<=5000000,{g}=INT({g})),{g}=0)',
        f'IF({e}="OPEN",{g}=5000000,TRUE)',
        f'IF({aligned},AND({h}<>"-",{i}<>"-"),IF({personal},AND({h}<>"-",{i}="-"),AND({h}="-",{i}="-")))']
    if r>2: controls.append(f'B{r-1}<={b}')
    valid='AND('+','.join(controls)+')'
    ref=f'{ran("A")},{f},{ran("D")},{d},{ran("E")}'
    linked=f'AND({f}>0,{f}<{a},{f}=INT({f}))'
    returned=f'SUMIF({ran("F")},{f},{ran("G")})'
    capacity=f'SUMIF({ran("A")},{f},{ran("G")})'
    release=f'COUNTIFS({ref},IF({e}="CLEAR","NOTICE","CHANGE"),{ran("H")},{h},{ran("I")},{i})=1'
    resolve=f'IF({rollback},AND({linked},COUNTIFS({ref},"DRAW")=1,{returned}<={capacity}),IF({action},AND({linked},{release},COUNTIF({ran("F")},{f})=1),{f}=0))'
    return [valid,resolve,
        f'IF({kind("DRAW MEMO")},{g},IF({rollback},-{g},0))',
        f'IF({e}="NOTICE",1,IF({e}="CLEAR",-1,0))',
        f'IF({e}="CHANGE",1,IF({kind("CANCEL CALL")},-1,0))',
        f'IF({kind("OPEN RIGHT")},{a},0)',f'IF({kind("OPEN CALL")},{a},0)',
        f'IFERROR(IF(AND(K{r},L{r}),0,1),1)']

def review_formulas(r,source,last):
    def ran(c):return f'{source}!${c}$2:${c}${last}'
    a,b,c,d,e,f,g,h,i=(f'{k}{r}' for k in 'ABCDEFGHI')
    prefix=f'{ran("A")},">0",{ran("A")},"<="&{c}'
    group=f'{prefix},{ran("D")},{d}'
    safety=[f'COUNTA({a}:{i})=9',f'COUNT({b}:{c},{e}:{f},{i})=5',
        f'COUNTIF($A$2:{a},{a})=1',f'AND({b}>=1,{b}<=30,{b}=INT({b}))',
        f'AND({c}>0,{c}=INT({c}),{c}<={last-1})',f'COUNTIFS({prefix})={c}',
        f'COUNTIFS({prefix},{ran("B")},">"&{b})=0',
        f'SUMIFS({ran("R")},{prefix})=0',f'COUNTIFS({group},{ran("E")},"OPEN")=1',
        f'AND({e}>0,{f}>=0,INT({e})={e},INT({f})={f},OR({i}=1,{i}=0))']
    def latest(what,event):
        return f'INDEX({ran(what)},_xlfn.MAXIFS({ran(event)},{group}))'
    tests=[f'{f}<>L{r}',f'{e}>M{r}',f'N{r}>0',f'O{r}>0',f'{g}<>P{r}',f'OR({g}<>Q{r},{h}<>R{r})',f'AND({i}=1,N{r}=0,O{r}=0)']
    message='&'.join(f'IF({test},"{k}","")' for k,test in zip('BLNCPAD',tests))
    return ['AND('+','.join(safety)+')',f'SUMIFS({ran("G")},{group},{ran("E")},"OPEN")',
        f'SUMIFS({ran("M")},{group})',f'K{r}-L{r}',f'SUMIFS({ran("N")},{group})',
        f'SUMIFS({ran("O")},{group})',latest('H','P'),latest('H','Q'),latest('I','Q'),
        f'IFERROR(IF(J{r},{message},"STOP"),"STOP")',f'IFERROR(IF(S{r}="","OK",S{r}),"STOP")']

def output_rows(file,index,nrows):
    with zipfile.ZipFile(file) as x:
        ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
        strings=[''.join(el.itertext()) for el in ET.fromstring(x.read('xl/sharedStrings.xml'))]
        page=ET.fromstring(x.read('xl/worksheets/sheet%d.xml'%index))
        rows={}
        for el in page.findall('.//s:c',ns):
            v=el.find('s:v',ns)
            value=v.text if v is not None else None
            if el.get('t')=='s':value=strings[int(value)]
            elif el.get('t') in ('n',None) and value: value=int(value)
            rows[el.attrib['r']]=value
        for i in range(2,nrows+2):
            if any((rows.get(c+str(i)) is None) for c in 'AT'):
                raise ValueError('Uncalculated workbook '+str(index)+' row '+str(i))
            yield rows['A'+str(i)],Result(*(rows.get(c+str(i)) for c in 'KLMNOPQRT'))

def recalculate(root,files):
    root=Path(root).absolute()
    cache=root/'computed'
    cache.mkdir()
    env=dict(os.environ, HOME=str(root),TMPDIR=str(root),XDG_CACHE_HOME=str(root),XDG_STATE_HOME=str(root),XDG_CONFIG_HOME=str(root))
    # Limit transient font discovery to one available family on minimal Linux runners.
    fonts=Path('/usr/share/fonts/truetype/liberation')
    if fonts.is_dir():
        cfg=root/'studyfonts.conf'
        cfg.write_text(f'<fontconfig><dir>{fonts}</dir><cachedir prefix="xdg">fontconfig</cachedir></fontconfig>')
        env["FONTCONFIG_FILE"]=str(cfg)
        if root.name=='force': env['XDG_CACHE_HOME']=str(root.parent)
    cmd=['soffice','--headless', '--convert-to','xlsx','--outdir',str(cache),*map(str,files)]
    run=subprocess.run(cmd,capture_output=True,text=True,timeout=100,env=env)
    if run.returncode or not all((cache/f.name).exists() for f in files):
        raise RuntimeError(run.stdout+run.stderr)
    return cache

def run():
    events,cases,labels=inputs()
    fs=list(probes(events,cases))
    with tempfile.TemporaryDirectory(dir='.') as folder:
        d=Path(folder).absolute()
        file=d/'Register.xlsx'
        faults=d/'Probes.xlsx'
        count=build(file,[('',events,cases)])
        build(faults,[(str(i),es,[r]) for i,(_,es,r,_) in enumerate(fs)])
        folder=recalculate(d,[file,faults])
        rows=dict(output_rows(folder/file.name,3,len(cases)))
        hazard=[]
        for i,(name,es,r,want) in enumerate(fs):
            received=next(output_rows(folder/faults.name,3+2*i,1))[1].code
            other=replay(es,r)[0].code
            hazard.append(dict(probe=name,id=r.id,desired=want,review=received,reference=other))
        summary,detail=comparisons(events,cases,labels)
        errors=[]
        for row,r in zip(detail,cases):
            y=rows[r.id]
            z=replay(events,r)[0]
            row['sheet']=y.code
            if y!=z or y.code!=labels[r.id]:
                errors.append([r.id,y,z])
        summary.update(workbook_exact_disagreements=errors,formula_cells=count,probes=hazard)
        print(json.dumps(summary,indent=2))
        if errors or summary['label_errors'] or any(h['desired']!=h['review'] or h['desired']!=h['reference'] for h in hazard):
            raise SystemExit(1)
        if '--write' in sys.argv:
            for f in [file,faults]:
                shutil.copyfile(folder/f.name,f.name)
            with open("outcomes.csv","w",newline="") as out:
                writer=csv.DictWriter(out,fieldnames=list(detail[0]))
                writer.writeheader()
                writer.writerows(detail)
            Path("summary.json").write_text(json.dumps(summary,indent=2)+'\n')
        if '--check' in sys.argv:
            if summary!=json.loads(Path("summary.json").read_text()):
                raise ValueError('Mismatch in summary')
            with open("outcomes.csv",newline="") as f:
                if list(csv.DictReader(f))!=[{k:str(v) for k,v in row.items()} for row in detail]:
                    raise ValueError('Mismatch in outcome table')
            if rows!=dict(output_rows(Path("Register.xlsx"),3,len(cases))):
                raise ValueError('Stored baseline did not match fresh computation')

if __name__=='__main__':
    run()
