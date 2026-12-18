"""Fetch selected public authorities into memory for inspection. No credentials or archived originals."""
import hashlib,sys,urllib.request,re,subprocess,datetime
from lxml import html

URL={
 'sec':'https://www.sec.gov/files/litigation/investreport/34-84429.pdf',
 'sec2':'https://www.sec.gov/litigation/investreport/34-84429.pdf',
 'sheet':'https://www.gov.uk/guidance/creating-and-sharing-spreadsheets',
 'protect':'https://support.microsoft.com/en-us/office/protect-a-worksheet-3179efdb-1285-4d49-a9c3-f4ca36276de6',
 'icaew':'https://www.icaew.com/technical/technology/excel-community/20-principles-for-good-spreadsheet-practice',
 'occ3':'https://www.occ.gov/publications-and-resources/publications/comptrollers-handbook/files/accts-rec-inventory-financing/pub-ch-accts-rec-inventory-financing.pdf',
 'far16':'https://www.acquisition.gov/far/52.232-16',
 'far503':'https://www.acquisition.gov/far/32.503-6',
 'far503b':'https://www.acquisition.gov/far/32.503-4',
 'far503c':'https://www.acquisition.gov/far/32.503-3',
 'far':'https://www.acquisition.gov/far/32.805',
 'far802':'https://www.acquisition.gov/far/32.802',
 'far33':'https://www.acquisition.gov/far/52.232-33',
 'far23':'https://www.acquisition.gov/far/52.232-23',
 'wa406':'https://app.leg.wa.gov/RCW/default.aspx?cite=62A.9A-406',
 'wa322':'https://app.leg.wa.gov/RCW/default.aspx?cite=62A.9A-322',
 'fbi':'https://www.ic3.gov/PSA/2024/PSA240911',
 'fbiGuide':'https://www.fbi.gov/how-we-can-help-you/scams-and-safety/common-frauds-and-scams/business-email-compromise',
 'occ':'https://www.occ.treas.gov/publications-and-resources/publications/comptrollers-handbook/files/accounts-receivable-inventory-financing/pub-ch-accounts-receivable-inventory-financing.pdf',
 'occ2':'https://www.occ.gov/publications-and-resources/publications/comptrollers-handbook/files/accounts-receivable-inventory-financing/pub-ch-accounts-receivable-inventory-financing.pdf',
 'gao':'https://www.gao.gov/assets/gao-25-107721.pdf',
}
def retrieve(key,metadata=None):
    with urllib.request.urlopen(URL[key],timeout=23) as f:
        blob=f.read(20000000)
        if metadata is not None:
            metadata.update(id=key,request=URL[key],final=f.url,at=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),status=f.status,bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest())
        print(key,datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),f.url,f.status,len(blob),hashlib.sha256(blob).hexdigest(),f.headers.get('Last-Modified'),flush=True)
    if blob[:4]==b'%PDF':
        t=subprocess.run(['pdftotext','-layout','-','-'],input=blob,capture_output=True,check=True).stdout.decode()
        pages=[' '.join(b.split()) for b in t.split('\f') if b.strip()]
    else:
        tree=html.fromstring(blob)
        for x in tree.xpath('//script|//style|//nav'):
            x.drop_tree()
        main=tree.xpath('//main|//article|//*[@id="content-main"]')
        target=(main or [tree])[0]
        pages=[' '.join((' '.join(target.itertext())).split())]
    print('normalized',hashlib.sha256('\f'.join(pages).encode()).hexdigest(),len(pages),flush=True)
    if metadata is not None:
        metadata.update(normalized=hashlib.sha256('\f'.join(pages).encode()).hexdigest(),pages=len(pages))
    return pages
if __name__=='__main__':
    for k in sys.argv[1].split(','):
        try: pages=retrieve(k)
        except Exception as e: print(k,str(e));continue
        if len(sys.argv)<3:
            print(pages[0][:240])
        elif sys.argv[2]=='show':
            for s in sys.argv[3:]:
                print(s,pages[int(s)-1])
        else:
            for n,p in enumerate(pages,1):
                for m in re.finditer(sys.argv[2],p,re.I):
                    print(n,p[max(0,m.start()-90):m.end()+170])
