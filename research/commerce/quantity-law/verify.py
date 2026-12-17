"""Offline integrity checks for an exploratory, US-only legal note.
Run without arguments for compact receipt checks. --raw DIR re-extracts
passage pins from pre-fetched official sources (files named by source ID).
"""
import argparse, datetime, hashlib, json, re
from pathlib import Path
from xml.etree import ElementTree as E
from urllib.parse import urlsplit

HERE=Path(__file__).resolve().parent
PUB='2026-12-15'
ANNUAL=[
    ('q3','e748','i748r','748.4 748.9 748.10 748.11'),
    ('p3','e750','i750','750.7 750.8 750.9 750.10 750.11'),
    ('s3','e758','i758','758.1 758.4 758.5 758.8'),
    ('r2','e74010','i74010','740.10'),
    ('rec3','e762r','i762','762.2 762.6'),
    ('f','e30','i30r','30.1 30.4 30.6 30.9 30.10 30.28 30.29 30.60')]
PANEL={
    '748.4 748.9 748.10 748.11 S1-748 S2-748':
        'e748 a748 f748 b748 i748r h_748 n_748 c748 m748 m_748 now748',
    '750.7 750.8 750.9 750.10 750.11':
        'e750 k750 a750 f750 x750 j750r b750 i750 c750 d750r now750',
    '758.1 758.4 758.5 758.8':
        'e758 a758 f758 b758 i758 k758 c758 d758 now758',
    '740.10':'e74010 a74010 b74010 i74010 now74010',
    '762.2 762.6':'e762r i762 now762',
    '30.1 30.4 30.6 30.9 30.10 30.28 30.29 30.60':
        'e30 a30 f_30 h30 u_30 n_30 b30 i30r i30 j30 m30 now30'}
# No legal inference from a word count or absence. XML P nodes only.
SEARCH='decrement'
def check(t,reason):
    if not t: raise ValueError(reason)
def sha(b):
    return hashlib.sha256(b).hexdigest()
def norm(n):
    return ' '.join(''.join(n.itertext()).split())
def paragraphs(root,sec,gov=False):
    if gov:
        n=next(x for x in root.iter("SECTION")
               if (x.findtext("SECTNO") or "").strip().endswith(sec))
        for el in list(n):
            if el.tag=='EDNOTE':n.remove(el)
    else:
        if sec.startswith('S'):
            sup,part=sec[1:].split('-')
            s='Supplement No. '+sup+' to Part '+part
            tag='DIV9'
        else:s,tag=sec,'DIV8'
        n=next(x for x in root.iter(tag) if x.get('N')==s)
    a=list(map(norm,n.iter('P')))
    check(a,sec)
    return a
def digest(pars):
    return sha(''.join(''.join(pars).split()).encode())
def date(r):
    m=re.search(r'/full/(\d{4}-\d{2}-\d{2})/',r['url'])
    return m.group(1) if m else None
def panel(raw):
    annual=[]
    for suffix,e,i,sections in ANNUAL:
        for y,key in [('25',e),('26',i)]:
            doc='g'+y+suffix
            root=E.parse(raw/doc)
            yr='20'+y+'-01-01'
            check(root.findtext('FDSYS/DATE')==yr,doc)
            for s in sections.split():
                a=digest(paragraphs(root,s,True))
                b=digest(paragraphs(E.parse(raw/key),s))
                check(a==b,('annual body mismatch',doc,s))
                annual.append([doc,key,s])
    groups={}
    hits=[]
    for secset,docs in PANEL.items():
        for doc in docs.split():
            root=E.parse(raw/doc)
            for s in secset.split():
                a=paragraphs(root,s)
                groups.setdefault(s,{}).setdefault(digest(a),[]).append(doc)
                for j,z in enumerate(a):
                    if SEARCH in z.lower():hits.append([doc,s,j])
    return dict(annualPMatches=annual,groupedPBodySha256=groups,decrementLiteralHits=hits)
# source, exact legal locator, XML section, zero-based inclusive P ranges.
PINS={
'BOOK':('now30','§30.1(c), Shipment and Split shipment','30.1','123,128'),
'SPLIT':('now30','§30.28, opening and (a)–(b)','30.28','*'),
'GP':('now7362','§736.2(b)(9)–(10)','736.2','36-37'),
'UPDATE':('now7642','§764.2(g)(1)–(2)','764.2','6-10'),
'PRE':('now758','§758.2(b)(5)','758.2','2,7'),
'MULTI':('now748','§748.4(d)–(f)','748.4','9-13'),
'BLOCK':('now748','Part 748 Supp. 1 Blocks 11, 22–24','S1-748','15,27-39'),
'SUPPORT':('now748','§748.9(b)–(g)','748.9','1-26'),
'PRC':('now748','§748.10(a)–(d), including notes','748.10','0-21'),
'SUB':('now748','§748.11(a),(d)','748.11','0-4,14-16'),
'SCOPE':('now750','§750.7(a)(1)–(2),(d)','750.7','0-1,38'),
'LIMIT':('now750','§750.7(f)','750.7','40'),
'TOL':('now750','§750.11 opening, (a),(b)(1)–(2)','750.11','0-4'),
'CHANGE':('now750','§750.7(c),(h)(4),(i)–(j)','750.7','4-37,51-53'),
'TERM':('now750','§750.7(g)','750.7','41-47'),
'REVOKE':('now750','§750.8','750.8','*'),
'DUP':('now750','§750.9','750.9','*'),
'TRANSFER':('now750','§750.10(a)–(c)','750.10','*'),
'SHIP':('now758','§758.4(a)–(d)','758.4','*'),
'DOC':('now758','§758.5(a)–(b)','758.5','0-1'),
'ORDER':('now758','§758.8(a)–(b)','758.8','0-1'),
'RPL':('now74010','§740.10(a),(b)(1)–(3)','740.10','0-35'),
'RPLGATE':('now7402','§740.2(a)(9)(ii)(A),(b)–(d)','740.2','29-30,66-68'),
'EEI':('now758','§758.1(b)(2),(c),(e),(f),(g)(1)','758.1','1,3,14-21,23-29'),
'ITN':('now30','§30.1(c), Internal Transaction Number, Proof of filing citation','30.1','85,112'),
'FILING':('now30','§30.4(a)(8),(b)(2), predeparture and transport-specific filing','30.4','1,9,13-20'),
'VALUE':('now30','§30.6(a)(15),(17),(b)(8),(15),(16)','30.6','28,30-42,70,81-91'),
'CORRECT':('now30','§30.9(a)–(b)','30.9','*'),
'REPAIR':('now30','§30.29(a)(2),(b)(2)','30.29','3,5'),
'EEICOPY':('now30','§30.10(a)','30.10','0-1'),
'CONF':('now30','§30.60(a),(b)(2),(c)–(e)','30.60','0,10-17'),
'RECORD':('now762','§762.2(a)','762.2','0-6'),
'RETAIN':('now762','§762.6(a)–(b)','762.6','*'),
'RS':('now7426','§742.6(a)(6)(iii)(A)(1), Note 1','742.6','18-20'),
'NOTE':('now74310','§743.10(a)–(d)','743.10','0-17'),
'USE':('now74424','§744.24(a)–(b),(e)','744.24','0-6,14'),
'POLICY':('now748','Part 748 Supp. 2 (dd) opening and (dd)(1)(i)–(iii)','S2-748','147-151'),
'AIPO':('a748','Part 748 Supp. 2 (c)(3)–(4), historical','S2-748','8-9'),
'EARLY':('e750','§750.7(g) introductory text, 2025-01-01','750.7','41'),
'SHORT':('k750','§750.7(g) introductory text, 2025-01-15','750.7','41'),
}
FR={
'TRADE':('ftr2025','90 FR 39112 DATES, 39116–17 explanation, 39121 §30.10 note, 39122–23 §30.60(c)(4)','58,518-520,648-649,1351-1359,1530-1552'),
'FIX':('ftrfix','90 FR 41776–77 correction, DATES and §§30.1,30.3, Appendix B','46,57-98'),
'ENTRY':('ftrupdate','91 FR 30485–86 correction §30.6(b)(13)','45,67-71,144-154'),
'AISET':('frjan','90 FR 4544 DATES, 4552 rationale, 4564 Supp.2(c), 4567 amendment 20','103-123,1137-1150,2744-2762,3188-3215'),
'REV':('frguns','90 FR 47170 DATES, 47187 explanation, 47194–95 amendment 18','106,1991-1994,2925-2950'),
'CNMO':('frh20','91 FR 1685 DATES, 1688 Part 748 Supp.2(dd)(1)(iii)','50-52,491-504'),
'SUNSET':('frnov','91 FR 74970 summary and DATES, 74976–77 RS, 74980 amendment 20','129-137,1002-1013,1066-1121,1516-1517')}
def indices(spec,offset=0):
    for bit in spec.split(','):
        a=bit.split('-')
        yield from range(int(a[0])-offset,int(a[-1])+1-offset)
def passages(raw):
    out={}
    for k,(doc,loc,s,p) in PINS.items():
        pars=paragraphs(E.parse(raw/doc),s)
        ids=list(range(len(pars))) if p=='*' else list(indices(p))
        seq=[pars[i] for i in ids]
        out[k]=dict(receipt=doc,locator=loc,node=s,pZeroBased=p,
                    count=len(seq),pBodySha256=digest(seq))
    for k,(doc,loc,span) in FR.items():
        lines=(raw/doc).read_bytes().split(b'\n')
        x=b'\n'.join(lines[i] for i in indices(span,1))
        out[k]=dict(receipt=doc,locator=loc,lfLinesOneBased=span,joinedLinesSha256=sha(x))
    out['FAQ']=dict(receipt='ftrfaq',locator='Census, Frequently Asked Questions of the Foreign Trade Regulations, footer updated 2026-04-07. PDF pp. 7–8 Company A Value and License Value, pp. 8–9 Repairs and Replacements, p.12 Confidentiality. Guidance only. Metadata 2026-04-08 UTC, first public release unverified.')
    out['STANCE']=dict(receipt='bisMay3',locator='BIS May 13 2025 press release, paragraph preceding quoted statement of Under Secretary')
    out['GUIDE']=dict(receipt='ecp1',locator='BIS Export Compliance Guidelines, printed pp. 14, 25, 37 (PDF pp. 18, 29, 41), risk assessment, audits, follow-up. Guidance only. PDF metadata 2016, public release date unverified.')
    return out
def selected():
    ids=set()
    for suffix,e,i,_ in ANNUAL:
        ids.update(['g25'+suffix,'g26'+suffix,e,i])
    for x in PANEL.values():ids.update(x.split())
    for x in [PINS,FR]:
        ids.update(z[0] for z in x.values())
    ids.update('titles frnew frnewc frdec16 frdec17 frfront16 frfront17 ftrfaq v748 v750 v758 v30 v74010 v7402 v762 v74310 bisMay3 ecp1'.split())
    return ids

def rawcheck(raw):
    a=panel(raw)
    b=passages(raw)
    check((raw/'bisMay3').read_bytes().find(b'instructed BIS enforcement officials not to enforce')>=0,'non-enforcement')
    check(next(t for t in json.loads((raw/'titles').read_text())['titles'] if t['number']==15)['up_to_date_as_of']==PUB,'cutoff')
    check(json.loads((raw/'frnewc').read_text())['count']==0,'Census')
    check([x['document_number'] for x in json.loads((raw/'frnew').read_text())['results']]==['2026-25552'],'BIS')
    # Limited falsification of date inferences. No conclusion about intervening days.
    p=lambda k,s: paragraphs(E.parse(raw/k),s)
    for doc in PANEL['750.7 750.8 750.9 750.10 750.11'].split():
        t=p(doc,'750.7')
        check('both the quantity and value' in t[40],('quantity',doc))
        check(('742.6(a)(6)(iii)(A)' in t[41])==(doc in ['k750','a750','f750','x750']),('one year',doc))
        x=p(doc,'750.11')
        check('under one license' in x[2] and '10%' in x[2] and 'No further shipment' in x[1],('tolerance',doc))
    for doc in PANEL['748.4 748.9 748.10 748.11 S1-748 S2-748'].split():
        x=p(doc,'S2-748')
        check(any('Purchase orders for Artificial Intelligence' in w for w in x)==(doc in ['a748','f748','b748','i748r','h_748','n_748','c748']),('PO',doc))
        check(any('aggregate TPP' in w and '50 percent' in w for w in x)==(doc in ['h_748','n_748','c748','m748','m_748','now748']),('CNMO',doc))
        check('should ensure' in p(doc,'748.10')[19],('should',doc))
        check('Multiple shipments.' in p(doc,'748.4')[12],('multi',doc))
    for doc in PANEL['30.1 30.4 30.6 30.9 30.10 30.28 30.29 30.60'].split():
        for s,a1,a2 in [('30.6','(15) License value.','corresponds to the commodity'),('30.4','(8) Shipments that require a license from the BIS','postdeparture')]:
            check(any(t.startswith(a1) and a2 in t for t in p(doc,s)),(s,doc))
    check('foreign person' in p('n_30','30.10')[1] and 'foreign person' not in p('u_30','30.10')[1],'wording')
    check(p('now30','30.1')[123].startswith('Shipment.') and p('now30','30.1')[128].startswith('Split shipment.'),'definition')
    return dict(groupComparison=a,passages=b)

def build(raw):
    ids=selected()
    m=[json.loads((raw/(k+'.meta')).read_text()) for k in sorted(ids)]
    for z in m:
        check(z['httpStatus']==200 and sha((raw/z['id']).read_bytes())==z['sha256'],z['id'])
        if date(z):z['asOf']=date(z)
    e=[json.loads(f.read_text()) for f in sorted(raw.glob('*.meta'))]
    failed=[r for r in e if r['httpStatus']!=200]
    return dict(asOf=PUB,accessDayUTC='2026-12-17',legalReview='pending, research only',
                normalization='SHA256 of raw HTTP payload after transport decoding. P-body pins use UTF-8 XML P descendants joined in document order, all Unicode whitespace removed, no separator, GovInfo SECTION/EDNOTE excluded. FR line pins use LF-split raw bytes, one-based inclusive, selected in listed order, rejoined with single LF, no final LF.',
                limits='Current eCFR is editorial. Compare annual CFR and Federal Register, actual instrument and dated notices. Neither authoritativeness nor machine enforcement is established by byte equality.',
                sources=m,nonSuccess=failed,**rawcheck(raw))

PIN='f4fc91a8fca70ef8dfff08bb825c5e390b61f671b8be82416ddf4583908dee4a'
def compact():
    blob=(HERE/'sources.json').read_bytes()
    check(sha(blob)==PIN,'receipt register drift')
    r=json.loads(blob)
    check(r['asOf']==PUB,'comparison date')
    src={z['id']:z for z in r['sources']}
    check(len(src)==len(r['sources']) and set(src)==selected(),'selection')
    okhosts={'www.ecfr.gov','www.govinfo.gov','www.federalregister.gov','www.bis.gov','www.census.gov'}
    for k,z in src.items():
        u=urlsplit(z['url'])
        check(u.scheme=='https' and u.netloc in okhosts and z['httpStatus']==200 and z['bytes']>0,k)
        check(re.fullmatch('[a-f0-9]{64}',z['sha256']),k)
        t=datetime.datetime.fromisoformat(z['observed'])
        check(t.date().isoformat()==r['accessDayUTC'] and t.utcoffset()==datetime.timedelta(0),k)
        if date(z):check(z['asOf']==date(z)<=PUB,k)
    check(all(z['httpStatus']!=200 and z['id'] not in src for z in r['nonSuccess']),'non-success records')
    d=r['passages']
    check(set(d)==set(PINS)|set(FR)|{'GUIDE','FAQ','STANCE'},'passage IDs')
    for k,a in d.items():
        check(a['receipt'] in src and len(a['locator'])>5,k)
        if k in PINS:
            check((a['receipt'],a['locator'],a['node'],a['pZeroBased'])==PINS[k],k)
            check(re.fullmatch('[a-f0-9]{64}',a['pBodySha256']) and a['count']>0,k)
        if k in FR:
            check((a['receipt'],a['locator'],a['lfLinesOneBased'])==FR[k],k)
            check(re.fullmatch('[a-f0-9]{64}',a['joinedLinesSha256']),k)
    c=r['groupComparison']
    groups=c['groupedPBodySha256']
    pairs=c['annualPMatches']
    check(len(pairs)==48 and len({tuple(p) for p in pairs})==48,'annual')
    count=0
    for keys,docs in PANEL.items():
        for s in keys.split():
            ids=sum(groups[s].values(),[])
            check(sorted(ids)==sorted(docs.split()),s)
            count+=len(ids)
    check(count==264 and len(groups)==26 and c['decrementLiteralHits']==[],'panel')
    for k,i,s in pairs:
        check(k in src and date(src[i])=='20'+k[1:3]+'-01-01' and s in groups,k)
    for s in ('748.4','748.9','748.10','748.11','S1-748','750.11','758.4','758.5','740.10','30.28'):
        check(len(groups[s])==1,s)
    check(len(groups['750.7'])==3,'validity')
    return r

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--raw',type=Path,help='verify previously saved government originals by ID, strict hash comparison')
    a.add_argument('--list',action='store_true',help='print pinned source IDs and URLs only, no network')
    a=a.parse_args()
    r=compact()
    if a.list:
        for z in r['sources']:print(z['id'],z['url'])
        return
    print('REGISTER OK | 94 receipts | 50 locators | 48 annual comparisons | 264 dated section/supplement observations')
    if not a.raw:
        print('Receipt integrity and internal consistency only. Use --raw DIR for primary byte and extraction checks.')
        return
    bad=[]
    for z in r['sources']:
        f=a.raw/z['id']
        if not f.is_file():bad.append([z['id'],'missing'])
        elif sha(f.read_bytes())!=z['sha256']:bad.append([z['id'],'different bytes'])
    check(not bad,('source drift, review required',bad))
    for k,v in rawcheck(a.raw).items():check(r[k]==v,('different extraction',k))
    print('RAW OK | pinned bodies, XML comparisons, FR spans and selected date predicates. Interpretation requires review.')
if __name__=='__main__':main()
