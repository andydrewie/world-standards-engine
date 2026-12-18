"""Compare independent committee HTML receipts. Never promote a changed body to its prior raw receipt."""
from pathlib import Path
from hashlib import sha256
from lxml import html
import sys,json
from review_paths import ROOT
sys.path.insert(0,str(ROOT/'research/commerce/nvidia'))
import evidence as audit
def compare(directory):
    events,s=audit.history.evidence()
    out=[]
    for key in ['PLAN','HELD','TETER','CHAIR']:
        body=(directory/(key+'.raw')).read_bytes()
        canonical=html.fromstring(body).xpath('//link[@rel="canonical"]/@href|//meta[@property="og:url"]/@content')
        spec=audit.history.load_file('anchors.json')['documents'][key]
        text=audit.project(body,spec['mode'])
        bodyhash=sha256(body).hexdigest()
        def digest(a,b):
            return sha256('\n'.join(text[a-1:b]).encode('utf-8')).hexdigest()
        checks=[]
        for a,b,h in spec['spans']:
            matches=[(i,i+b-a) for i in range(1,len(text)+1-(b-a)) if digest(i,i+b-a)==h]
            checks.append(dict(original=[a,b],spanSHA256=h,alsoFoundAt=matches))
        out.append(dict(id=key,url=s[key]['url'],publicOn=s[key]['publicOn'],originalDigest=s[key]['sha256'],independentDigest=bodyhash,
                 formerBytesEqual=s[key]['sha256']==bodyhash,independentCanonicalURL=canonical,passages=checks))
    return out
if __name__=='__main__':print(json.dumps(compare(Path(sys.argv[1])),ensure_ascii=False,indent=2))
