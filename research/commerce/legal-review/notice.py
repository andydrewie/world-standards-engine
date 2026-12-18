"""Check filing and inspection law anchors against retained public originals."""
import hashlib,subprocess,sys,unicodedata,json
from pathlib import Path
from lxml import html
BASE=Path(__file__).resolve().parent
def flat(s):return ' '.join(unicodedata.normalize('NFKC',s).split())
def digest(b):return hashlib.sha256(b).hexdigest()
def check(x,k):
    if not x:raise ValueError(k)
SOURCES={
'usc44old-1503':('2023 U.S. Code, Title 44 §1503 p.54',[(1,78,104,'immediately available for public')]),
'usc44old-1507':('2023 U.S. Code, Title 44 §1507 pp.57–58',[(1,129,135,'actual knowledge'),(2,4,27,'specifically provided by statute')]),
'slip-118-267':('Federal Register Modernization Act of 2024, approved 4 January 2025, §2(a)(2), (c), 138 Stat. 2983–84',[(1,13,46,'section 1507'),(2,1,17,'immediately available for public inspection')]),
'usc44-1503':('2024 U.S. Code, Title 44 §1503 p.54, including 4 January 2025 amendment',[(1,93,109,'immediately available for public inspection')]),
'usc44-1505':('2024 U.S. Code, Title 44 §1505(a) p.55',[(1,81,103,'Presidential proclamations and Executive')]),
'usc44-1507':('2024 U.S. Code, Title 44 §1507 p.58, including 4 January 2025 amendment',[(1,24,56,'specifically provided by statute')]),
'usc5-552':('2024 U.S. Code, Title 5 §552(a)(1) p.109',[(1,27,68,'actual and timely notice')]),
'usc50-4821':('2024 U.S. Code, Title 50 §4821(a) p.1216',[(1,86,92,'553 through 559')]),
'court-caDC':('Humane Society v. USDA, D.C. Cir. No. 20-5291, slip opinion 22 July 2022, majority pp. 2,16–17,20 and dissent separately',[(2,1,15,'We hold that it must'),(16,26,35,'18.13(a)'),(17,1,16,'form and timing'),(20,1,21,'invoking a statutory exemption')]),
'frRemote':('91 FR 74975 Rulemaking Requirements no. 4 and 74999 filing notation',[(6,118,125,'delay in effective date'),(30,15,15,'4:15 pm')]),
'faq23':('BIS SME & AC/S IFR FAQ 29 December 2023 p.1 dates and whole text negative lexical control',[(1,1,11,'December 29, 2023')]),
}
def collect(d):
    out=[]
    rows={**SOURCES}
    for dt in ['2026-11-16','2026-12-15']:
        for sec in ['17.1','18.13']:
            rows['cfr-'+sec+'-'+dt+'-web']=('1 CFR §'+sec+' eCFR '+dt,[])
    for f,(loc,spans) in rows.items():
        b=(d/f).read_bytes()
        receipt=json.loads((d/(f+('.receipt' if f=='frRemote' else '.json'))).read_bytes())
        check(digest(b)==receipt['sha256'],f)
        rec=dict(id=f,url=receipt['url'],retrievedUtc=receipt.get('retrieved') or receipt.get('retrievedUtc') or receipt.get('acquiredUtc') or receipt.get('observed'),
            locator=loc,sha256=digest(b),bytes=len(b),pins=[])
        if spans:
            pages=subprocess.run(['pdftotext','-raw','-','-'],input=b,capture_output=True,check=True).stdout.decode().split('\f')
            for page,a,z,m in spans:
                t=flat(' '.join(pages[page-1].splitlines()[a-1:z]))
                check(m in t,(f,page,a,z,m,t[:140]))
                rec['pins'].append(dict(page=page,linesInclusive=[a,z],sha256=digest(t.encode())))
            if f=='faq23':
                t=flat(' '.join(pages)).casefold()
                rec['lexicalCount']={k:t.count(k) for k in ['total compute','exclusive or primary','for an entity']}
        else:
            doc=html.fromstring(b,parser=html.HTMLParser(encoding='utf-8'))
            section,=doc.xpath('//div[@class="section"]')
            v=flat(section.text_content())
            check('confidential processing' in v or 'withdrawn from publication' in v,f)
            rec['pins'].append(dict(sectionSha256=digest(v.encode())))
            rec['finalURL']=receipt['finalURL']
        out.append(rec)
    return dict(normalization='Raw body SHA-256, PDF via pdftotext -raw one-based lines per page or HTML lxml UTF-8 div.section text_content with NFKC and collapsed whitespace for each span. Dated eCFR HTML accessible, point-in-time XML returned HTTP 406. Read paths on their own authority and dates.',sources=out)
if __name__=='__main__':
    got=collect(Path(sys.argv[1]))
    if '--make' in sys.argv[2:]:print(json.dumps(got,ensure_ascii=False,indent=2))
    else:
        check(got==json.loads((BASE/'notice.json').read_bytes()),'changed source')
        print('Verified',len(got['sources']),'inspection-law and contextual sources')
