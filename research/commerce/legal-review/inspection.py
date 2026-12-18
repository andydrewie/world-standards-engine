"""Independent early-warning source register. Read authorized local official receipts only."""
import hashlib,json,sys,re,subprocess,unicodedata
from pathlib import Path
from datetime import datetime, timezone, date
from zoneinfo import ZoneInfo
BASE=Path(__file__).resolve().parent
from review_paths import ROOT
sys.path.insert(0,str(ROOT))
from wse.commerce import history as history
NOW='America/New_York'
def guard(ok,reason):
    if not ok:raise ValueError(reason)
def hashb(b):return hashlib.sha256(b).hexdigest()
def flat(s):return ' '.join(unicodedata.normalize('NFKC',s).split())
def digest(s):return hashb(s.encode())
def stamps(t):
    v=datetime.fromisoformat(t)
    guard(v.tzinfo is not None,'timezone required')
    return {k:v.astimezone(z).isoformat().replace('+00:00','Z') for k,z in [('utc',timezone.utc),('eastern',ZoneInfo(NOW)),('taipei',ZoneInfo('Asia/Taipei'))]}
def marker(d,en,zh,**q):return dict(date=d,scope=en,scopeZh=zh,**q)
def initial(d):return [marker(d,'Rule as published','依刊登原文')]
def calendar(source):
    rows={
      'FR22':([marker('2022-10-07','Instructions 7, 9, 11, 17 and 25','修訂指示第 7、9、11、17、25 項'),
               marker('2022-10-12','Instruction 15','修訂指示第 15 項'),
               marker('2022-10-21','Instructions 2, 3, 5, 8, 12, 14, 16, 18, 19, 21, 23 and 26','修訂指示第 2、3、5、8、12、14、16、18、19、21、23、26 項')],[]),
      'FR23':([marker('2023-11-17','General date. Instruction 11 specifies a period from this date to 1 January 2026.','一般生效日。第 11 項指示另載適用期間至 2026 年 1 月 1 日。',statedEnd='2026-01-01')],[]),
      'FR24':(initial('2024-04-04'),[]),
      'HBM':(initial('2024-12-02'),[marker('2024-12-02','Instructions 2 and 6 and changes without a later compliance date','第 2、6 項及未另訂較晚遵循日的修訂'),
               marker('2024-12-31','Specified changes in instructions 4, 5, 15, 16, 17, 19, 20, 21, 23, 25, 29 and 31. See item limits in DATES.','第 4、5、15、16、17、19、20、21、23、25、29、31 項的特定修訂，須核對 DATES 所列範圍。')]),
      'DIFF':(initial('2025-01-13'),[marker('2025-05-15','Original general schedule only','原訂一般遵循日'),marker('2026-01-15','Original schedule for Part 748 Supplement 10 paragraphs 14, 15 and 18 only','原訂第 748 部分補編 10 第 14、15、18 段遵循日')]),
      'FABS':(initial('2025-01-16'),[marker('2025-01-31','New requirements under this rule, limited to the revised EAR text','僅本次修訂 EAR 條文所增的要求')]),
      'POLICY':(initial('2026-01-15'),[]),
      'DUTY':([marker('2026-01-15','Covered entries or withdrawals for consumption, clause (3) and Annex, subject to exceptions.','第 3 條及附件所指供消費之報關進口或自倉庫提領，另有例外。',at=stamps('2026-01-15T00:01:00-05:00'))],[]),
      'REMOTE':(initial('2026-11-19'),[]),
      'TECH':(initial('2026-12-15'),[])}
    return rows[source]
# Exact normalized fragments to test content in PI PDF, PI text and print PDF.
# The locator and hashes are for the selected fragments only.
FRAGMENTS={
'FR22':['necessary controls on advanced computing integrated circuits (ICs), computer commodities that contain such ICs',
        'Effective on October 12, 2022, is the following instruction'],
'FR23':['Country Group D:5 entities setting up cloud or data servers in other countries',
        'for an entity that is headquartered in, or whose ultimate parent company is headquartered in, either Macau',
        'This rule is effective November 17, 2023, except for amendatory instruction 11'],
'FR24':['This rule corrects inadvertent errors in those rules and makes additional clarifications for the two rules',
        'This rule is effective April 4, 2024'],
'HBM':['new controls for certain high bandwidth memory important for advanced computing',
       'have a compliance date of December 31, 2024'],
'DIFF':['artificial intelligence (AI) model weights for certain advanced',
        'paragraphs 14, 15, and 18 of supplement no. 10 to part 748'],
'FABS':['provide additional due diligence procedures regarding advanced computing integrated circuits',
        'assist foundries and Outsourced Semiconductor Assembly and Test'],
'POLICY':['from a presumption of denial to a case-by-case review',
          'The semiconductors covered by this rule are the Nvidia H200 and its equivalents',
          'the recipient has demonstrated sufficient security procedures'],
'DUTY':['imports of Covered Products will be subject to a 25 percent ad valorem duty rate',
        'on or after 12:01 a.m. eastern standard time on January 15, 2026'],
'REMOTE':['the purchaser in the transaction (directly or indirectly) or was the exclusive or primary (greater than 50 percent of total compute) remote end user of the data center computing capacity',
          'examine both end-use controls in § 744.23(a)(3) and in new § 744.24',
          'for an entity that is headquartered in, or whose ultimate parent company is headquartered in, either Macau',
          'a data center to or within any destination worldwide that is providing or will provide access to more than 12,000,000'],
'TECH':['a worldwide licensing requirement on certain critical quantum and semiconductor commodities',
        'backside power delivery (BSPD) software and technology']}
SIGNAL={
 'FR22':('Identify the affected chips, systems and equipment and separate the instructions by date.','辨別受影響的晶片、系統和設備，逐項核對日期。'),
 'FR23':('Check the intended entity, ultimate parent and overseas cloud or server use.','查明貨物是為哪個實體供應，並核實最終母公司和境外雲端或伺服器用途。'),
 'FR24':('Recheck corrections to both earlier semiconductor rules.','重新核對兩項既有半導體規則的修正。'),
 'HBM':('Identify covered high-bandwidth memory and the applicable compliance date.','辨別適用品項中的高頻寬記憶體及遵循日期。'),
 'DIFF':('Review the planned framework and separate the different compliance intervals.','查核擬議架構的適用範圍及各項遵循期間。'),
 'FABS':('Ask which foundry and outsourced assembly and testing checks need revision.','查明晶圓代工及委外封裝測試的哪些查核須調整。'),
 'POLICY':('Test which H200 applications could qualify for conditional case-by-case review. An application still needs a decision.','查明哪些 H200 申請可能符合附條件的逐案審查標準，申請仍須另獲決定。'),
 'DUTY':('Check the covered product, entry time and exceptions to the import duty.','核對貨品、報關時間和進口關稅的例外條件。'),
 'REMOTE':('Review covered purchasers and remote beneficiaries separately from aggregate access. Check the rule’s commencement before relying on it.','分別查核受管制的採購人、遠端受益人及存取總量，採信新規前須核對生效時點。'),
 'TECH':('Recheck the classification of specified quantum and semiconductor items.','重新核對特定量子及半導體品項的分類。')}
LOCATOR={
 'FR22':'87 FR 62186–87, summary and DATES (a)–(c)',
 'FR23':'88 FR 73458 DATES, 73482 purpose, 73495 §744.23(a)(3)(i)',
 'FR24':'89 FR 23876, summary and DATES',
 'HBM':'89 FR 96790, summary and DATES',
 'DIFF':'90 FR 4544, summary and DATES',
 'FABS':'90 FR 5298, summary and DATES',
 'POLICY':'91 FR 1684–85, especially 1685 summary and DATES',
 'DUTY':'91 FR 2446, Proclamation 11002 clause (3), and 2449 Annex',
 'REMOTE':'91 FR 74970 DATES, 74973 preamble, 74977 §744.23(a)(3)(i)(A), 74978 §744.24(a)(1)',
 'TECH':'91 FR 82664, summary and DATES'}

def receipt(d,label):
    b=(d/label).read_bytes()
    r=json.loads((d/(label+'.json')).read_bytes())
    guard(hashb(b)==r['sha256'] and len(b)==r['bytes'] and r['url']==r['finalURL'],label)
    return b,dict(url=r['url'],bytes=len(b),sha256=r['sha256'],retrievedUtc=stamps(r['retrieved'])['utc'],lastModified=r['lastModified'])
def pages(blob):
    v=subprocess.run(['pdftotext','-raw','-','-'],input=blob,check=True,capture_output=True).stdout.decode('utf-8').split('\f')
    if not v[-1].strip():v.pop()
    return [flat(x) for x in v]
def locate(s,pi,pr,raw,occurrence):
    def where(pp):
        h=[(i+1,p.index(s)) for i,p in enumerate(pp) if s in p]
        guard(h,('missing text',s))
        return h[occurrence]
    a,b=where(pi)
    c,d=where(pr)
    r=raw.rindex(s) if occurrence==-1 else raw.index(s)
    guard(pi[a-1][b:b+len(s)]==pr[c-1][d:d+len(s)]==raw[r:r+len(s)]==s,s)
    return dict(inspectionPage=a,inspectionStart=b,publishedPage=c,publishedStart=d,
                rawTextStart=r,chars=len(s),sha256=digest(s))
def dates_snip(k,pp,early):
    if k=='DUTY':
        p=8 if early else 4
        i=pp[p-1].index('imports of Covered Products will be subject to a 25 percent')
        s=pp[p-1][i:]
        t=s[:s.index('unless such action is expressly')]
    else:
        p=next(i+1 for i,r in enumerate(pp) if 'DATES:' in r)
        a=' '.join(pp[p-1:p+1])
        i=a.index('DATES:')
        s=a[i:]
        t=re.split(r'(?:d\. Comments|Comments must be received|Comment due date|Comments due date|FOR FURTHER INFORMATION CONTACT|ADDRESSES:|For example, under Export Control Classification Number)',s)[0].strip()
    guard(38<=len(t)<2300,(k,early,len(t)))
    return t,dict(page=p,start=i,chars=len(t),sha256=digest(t),datePlaceholder='[INSERT' in t)
def build(d):
    ev,s,graph=history._data()
    pub={item['id']:item for item in s.values() if 'www.govinfo.gov/content/pkg/FR-' in item['url']}
    records=[]
    for e in ev:
        keys=[p['source'] for p in e['evidence'] if p['source'] in pub]
        if not keys:continue
        guard(len(keys)==1,'ambiguous source')
        k=keys[0]
        ref=pub[k]
        doc=ref['url'].rsplit('/',1)[-1].removesuffix('.pdf')
        short=doc=='2026-23529'
        m,meta=receipt(d,'meta' if short else 'meta-'+doc)
        t=json.loads(m)
        guard(t['document_number']==doc and t['publication_date']==e['publicOn']==ref['publicOn'] and t['filing_type']=='special',doc)
        guard(meta['url']=='https://www.federalregister.gov/api/v1/public-inspection-documents/'+doc+'.json',doc)
        fi=stamps(t['filed_at'])
        updated=stamps(t['pdf_updated_at'])
        first=fi['eastern'][:10]
        delta=(date.fromisoformat(t['publication_date'])-date.fromisoformat(first)).days
        pi,pi_ref=receipt(d,'inspection' if short else 'pi-'+doc)
        rx,txt=receipt(d,'rawpi' if short else 'txt-'+doc)
        guard(t['pdf_url']==pi_ref['url'] and t['raw_text_url']==txt['url'],doc)
        pi_ref.update(advertisedBytes=t['pdf_file_size'],sameAdvertisedLength=t['pdf_file_size']==len(pi),pages=t['num_pages'])
        p=pages(pi)
        guard(len(p)==t['num_pages'],doc)
        z=flat(rx.decode('utf-8'))
        b=(d.parent/'nv-court'/(k+'.raw')).read_bytes()
        pr=pages(b)
        guard(hashb(b)==ref['sha256'] and len(b)==ref['bytes'],k)
        printed=dict(url=ref['url'],sha256=ref['sha256'],bytes=ref['bytes'],pages=len(pr),registerAcquiredUtc=ref['acquiredUtc'])
        filetime=datetime.fromisoformat(fi['eastern'])
        pd=date.fromisoformat(t['publication_date'])
        moment=filetime.strftime('%-I:%M %p').lower()
        tag=f"[FR Doc. {doc} Filed: {filetime.strftime('%-m/%-d/%Y')} {moment}; Publication Date: {pd.strftime('%-m/%-d/%Y')}]"
        guard(tag in p[-1] and tag in z,doc)
        last='Filed '+filetime.strftime('%-m-%-d-%y').replace('-','–')+'; '+moment+']'
        guard(last in pr[-1] and doc.replace('-','–') in pr[-1],(doc,last))
        found=[locate(v,p,pr,z,-1 if k=='FR23' and i==1 else 0) for i,v in enumerate(FRAGMENTS[k])]
        prior,pi_dates=dates_snip(k,p,True)
        final,print_dates=dates_snip(k,pr,False)
        effective,compliance=calendar(k)
        for row in [*effective,*compliance]:
            for datefield in ['date','statedEnd']:
                if datefield not in row: continue
                expected=date.fromisoformat(row[datefield]).strftime('%B %-d, %Y')
                guard(expected in final.replace('January 13. 2025','January 13, 2025'),(k,row['date'],final[:135]))
        guard(not e.get('effectiveOn') or e['effectiveOn']==effective[0]['date'],e['id'])
        meta.update(stableSha256=digest(json.dumps({a:c for a,c in t.items() if a!='page_views'},ensure_ascii=False,sort_keys=True,separators=(',',':'))))
        english,chinese=SIGNAL[k]
        limit='A filing is a possible review signal. Establish actual access, applicable text and timing independently.'
        limit_zh='送交公開檢閱只提示可啟動審查，仍須另查實際取得時間、適用條文及生效時點。'
        if k=='DUTY':
            limit='A different public channel can precede the Federal Register process. Check the presidential publication separately.'
            limit_zh='另有公開管道可能早於聯邦公報程序，須另查總統公告。'
        elif k=='DIFF':
            limit='Separate the initial schedule, enforcement position and any subsequent action before reliance.'
            limit_zh='採信前須分別核對原訂時程、執法立場及後續措施。'
        elif k=='FR23':
            limit='Separate the general rule, any individual notices and cloud use. A broad rationale does not supply an unprinted numerical test.'
            limit_zh='分別核對一般規則、個別通知及雲端用途，不宜從概括理由推導條文未載明的數字門檻。'
        elif k=='REMOTE':
            limit='The on-behalf examples explain BIS’s interpretation. Neither percentage nor aggregate TPP determines coverage or permission by itself.'
            limit_zh='受託關係的例子屬該局解釋，使用比例或總 TPP 均無法單獨判定適用性或許可狀態。'
        records.append(dict(id=e['id'],source=k,documentNumber=doc,title=t['title'].strip(),publishedTitle=ref['title'],
            agency=t['agency_names'],filingType=t['filing_type'],filedAt=fi,pdfUpdatedAt=updated,initialReviewDay=first,
            publicationDate=t['publication_date'],effectiveDates=effective,complianceDates=compliance,
            calendarDaysToPrint=delta,earlySignal=english,earlySignalZh=chinese,limit=limit,limitZh=limit_zh,
            metadata=meta,inspection=pi_ref,rawText=txt,published=printed,
            comparison=dict(locator=LOCATOR[k],stampMatches=True,commonFragments=found,inspectionDates=pi_dates,publishedDates=print_dates)))
    guard(len(records)==len(pub)==10 and len({r['documentNumber'] for r in records})==10,'not ten instruments')
    return dict(version='public-inspection/1',
        method='Federal Register public inspection API special filing and PDF update stamps converted to UTC, US Eastern and Taipei. Review day is the Eastern filing date. Verify document and timestamps against the inspection PDF and official text footer, the print edition against its filing footer and the selected words against all three. Publication and commencement use printed terms. Agency and title describe inspection metadata. The print title uses the study citation.',
        limits='These are early review signals only. Later retrieval cannot prove original bytes, earliest availability, access, receipt, knowledge or permission. Inspection copies can change and contain date placeholders. Advertised PDF size differs from retrieved size. Each body is preserved by its own digest. Empty complianceDates means no separate schedule selected. Recheck all changes, savings, transition rules, orders, relief and enforcement. The windows measure calendar dates in the filing jurisdiction, with no inference about time to act.',
        normalization='Raw bodies by SHA-256. Metadata stableSha256 excludes page_views and uses sorted compact UTF-8 JSON. PDFs use pdftotext -raw, NFKC and collapsed whitespace separately by one-based page. Official plain text uses NFKC and collapsed whitespace for the whole document. Starts are zero-based Unicode characters. Date excerpts may cross onto the following normalized page joined by one space. Selected shared fragments only. Last-Modified headers add no proof of first availability.',
        records=records)
if __name__=='__main__':
    d=Path(sys.argv[1])
    data=build(d)
    if '--make' in sys.argv[2:]:
        print(json.dumps(data,ensure_ascii=False,indent=2))
    else:
        guard(data==json.loads((BASE/'inspection.json').read_bytes()),'registry mismatch')
        print('Replayed',len(data['records']),'instruments and',sum(len(x['comparison']['commonFragments']) for x in data['records']),'matched fragments')
