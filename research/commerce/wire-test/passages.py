"""Verify short passage digests against a local public exhibit or its pinned normalized text."""
from argparse import ArgumentParser
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import unicodedata

HERE=Path(__file__).resolve().parent
RAW='7b73c88b731fde26b159cdbf41ef823df0c90351f403a2d26fe025632c5c583b'
NORMAL='60f2f2a65a8bcc9e7231b9619c288902596dc6af94a3be5fcd1f67c1d757107b'
LOCATORS={
    '1.01 Borrowing Request and Business Day':(32720,33319),
    '1.01 DC Funding Conditions':(59995,62693),
    '1.01 Delayed Draw Availability Period and Delayed Draw Funding Date':(70211,70660),
    '1.01 reserves, Funding Date Capital Expenditure and Funding Date GPU Amount':(102162,103877),
    '1.01 Liquidity Requirement':(117030,118775),
    '1.01 Monthly Date and Monthly Payment Date':(123194,123588),
    '1.01 Power Reserve Requirement':(140736,141299),
    '2.01-2.02':(175858,178469),
    '2.03':(178469,181618),
    '2.04':(181618,182179),
    '2.06':(185189,187139),
    '2.07(a)-(c)':(187139,188551),
    '4.02 opening':(293428,293805),
    '4.02(e)-(m)':(300232,305336),
    '4.02(s)-(w), end paragraphs':(307167,311210),
    '6.12(b)(i)(A)':(361559,362307),
    '9.01':(432288,435300),
    '9.17(a) including notice of posting to lenders':(508728,510980),
    '1.01 Defaulting Lender':(66404,69786),
    '1.01 Required Lenders':(147079,147292),
    '1.01 Responsible Officer':(147433,147746),
    '1.01 Excess Unhedged Power Costs':(91116,92234),
    '1.01 Liquidity Reserve L/C':(118776,119809),
    '1.05 general time roll':(171279,171820),
    '3.11 use of proceeds':(274041,274679),
    '5.02 insurance':(313654,314331),
    '6.12(b) minimum liquidity and cure':(361559,365915),
    '8.03 Agent liability and knowledge':(395437,400554),
    '8.04 reliance by Agents':(400554,403935),
    '8.07 non-reliance by lenders':(409560,410347),
    '9.08(a)-(b) waiver consents':(476985,484255),
    '9.08(c)-(d) selected alternatives':(484255,487236),
    '9.13 counterparts and communication risk':(496073,497676),
}


# Mirror the checked normalization rule in research/commerce/nv-downstream/extract.py.
class Visible(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ignore=[]
        self.text=[]
    def handle_starttag(self,tag,attrs):
        if tag in {'script','style','ix:hidden','ix:header','noscript','template'}:
            self.ignore.append(tag)
    def handle_endtag(self,tag):
        if self.ignore and self.ignore[-1]==tag:
            self.ignore.pop()
    def handle_data(self,data):
        if not self.ignore:
            self.text.append(data)


def digest(raw):
    return sha256(raw).hexdigest()


def read(raw):
    if digest(raw)==RAW:
        parser=Visible()
        parser.feed(raw.decode('utf-8-sig'))
        parser.close()
        raw=' '.join(unicodedata.normalize('NFKC',' '.join(parser.text)).split()).encode()
    if digest(raw)!=NORMAL:
        raise ValueError('unverified document')
    return raw.decode()


def ledger(raw):
    source=read(raw)
    return dict(id='DN-CW40',issuer='CoreWeave',url='https://www.sec.gov/Archives/edgar/data/1769628/000176962826000129/ex1011.htm',
                filed='2026-03-31',accession='0001769628-26-000129',record='8-K exhibit 10.1, March 30, 2026',
                rawSHA256=RAW,normalizedSHA256=NORMAL,
                anchors=[dict(locator=name,start=a,stop=b,normalizedSliceSHA256=digest(source[a:b].encode()))
                         for name,(a,b) in LOCATORS.items()])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    data=ledger(args.source.read_bytes())
    if args.check:
        if data!=json.loads((HERE/'passages.json').read_text()):
            raise ValueError('locator drift')
        print('Public document and normalized passage hashes match.')
    else:
        print(json.dumps(data,indent=2))
