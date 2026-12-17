"""Check pinned public HTML saved locally as <key>.raw or the SEC filename. No network."""
from pathlib import Path
from html import unescape
import sys,json,re,hashlib
data=json.loads(Path(__file__).with_name('sources.json').read_text())
folder=Path(sys.argv[1])
markers={
 'fy25':['noncancelable purchase commitments with suppliers','our customers can generally cancel',
         'testing the effectiveness of controls relating to management',
         'significant inventory provisions and excess purchase obligation charges',
         'overall estimated exposure excludes amounts covered by credit insurance',
         '$81 million and $233 million of customer advances','prior to placing firm orders'],
 'april':['On April 9, 2025','April 14, 2025'],
 'q3fy25':['prior to placing firm orders','$101 million and $233 million of customer advances'],
 'q1c':['H20 excess inventory and purchase obligation charges 4,538'],
 'q1':['no material changes to our significant accounting policies',
       'Excess inventory purchase obligations (1) 4,310 2,095',
       '$287 million and $81 million of customer advances',
       'Deferred revenue additions (1) 6,493 553 Revenue recognized (2) (6,228) (341)',
       'there have been no changes in our internal control over financial reporting'],
 'q2':['Excess inventory purchase obligations (1) 3,154 2,095'],
 'q3':['Excess inventory purchase obligations (1) 2,770 2,095'],
 'fy26':['Excess inventory purchase obligations (1) 2,739 2,095',
         'noncancelable purchase commitments with suppliers'],
 'ts23':['Advance Payment by Customers','will be determined by mutual consent'],
 'ts24':['Advance Payment by Customers','will be determined by mutual consent'],
 'am24':['generally responsible for any unused materials','binding forecasts of demand'],
 'sm24':['remaining non-cancelable commitments were $6.2 billion'],
 'sm25':['remaining non-cancelable commitments were $1.6 billion']}
for key,row in data['issuer'].items():
    path=folder/(key+'.raw')
    if not path.exists(): path=folder/row['url'].split('/')[-1]
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=row['sha256']:raise SystemExit('Changed source '+key)
    html=raw.decode('utf-8','replace')
    text=''.join(unescape(re.sub('<[^>]+>','',html)).split()).lower()
    for needle in markers[key]:
        if ''.join(needle.split()).lower() not in text:raise SystemExit('Missing anchor '+needle)
    for ident,expected in data['ixbrl'].items():
        source,num=ident.split('.')
        if source==key:
            m=re.search(r'(<ix:nonFraction [^>]*id="'+num+'">)([^<]+)</ix:nonFraction>',html)
            attrs=dict(re.findall(r'(\w+)="([^"]+)"',m[1]),printed=m[2])
            if not expected.items()<=attrs.items():raise SystemExit('Changed fact '+ident)
    print(key,row['filingDate'],'verified')
