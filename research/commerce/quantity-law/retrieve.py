"""Optional replay of allowlisted US primary URLs in a fresh private RAM directory.
No request without explicit ID-URL lines from verify.py --list on standard input.
"""
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import urlparse
import hashlib,json,re,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
def get(row):
    key,url=row.strip().split(' ',1)
    if url[0].isdigit():
        day,provision=url.split()
        assert re.fullmatch('20[0-9]{2}-[0-9]{2}-[0-9]{2}',day)
        assert re.fullmatch('[0-9]{2,3}(?:\\.[0-9]{1,2})?',provision)
        q='section' if '.' in provision else 'part'
        url=f'https://www.ecfr.gov/api/versioner/v1/full/{day}/title-15.xml?{q}={provision}'
    p=urlparse(url)
    assert p.scheme=='https' and p.hostname in ('www.ecfr.gov','www.govinfo.gov','www.bis.gov','www.census.gov','www.federalregister.gov','www.cbp.gov','media.bis.gov')
    assert not p.username and not p.password and not p.port
    assert re.fullmatch('[A-Za-z0-9_-]{1,34}',key)
    if Path(key+'.meta').exists():return
    u=sum(z.stat().st_size for z in Path('.').iterdir() if z.is_file())
    if u > 41500000:raise ValueError('scratch cap')
    r=subprocess.run(['curl','--compressed','--proto','=https','--silent','--show-error','--max-time','26','--max-filesize','6500000' if key.startswith('ecp') else '1200000','-w','RECEIPT%{http_code} %{content_type}',url],capture_output=True)
    now=datetime.now(timezone.utc).isoformat(timespec='seconds')
    if r.returncode:
        print(key,r.returncode,r.stderr[:80],flush=True);return
    data,end=r.stdout.rsplit(b'RECEIPT',1)
    code,kind=end.decode().split(' ',1)
    m=dict(id=key,url=url,observed=now,bytes=len(data),httpStatus=int(code),mediaType=kind,sha256=hashlib.sha256(data).hexdigest())
    Path(key+'.meta').write_text(json.dumps(m,indent=2)+'\n')
    if code=='200':Path(key).write_bytes(data)
    print(key,code,len(data),m['sha256'][:12],flush=True)
    time.sleep(.3)
if __name__=='__main__':
    from verify import compact,check
    dest=Path.cwd().resolve()
    check(str(dest).startswith('/dev/shm/') and dest.name=='quantity-law','private memory only')
    check(dest.stat().st_mode & 0o077 == 0,'use private directory mode 0700')
    check(not any(dest.iterdir()),'use a new empty directory')
    valid={s['id']+' '+s['url'] for s in compact()['sources']}
    lines=[s.strip() for s in sys.stdin if s.strip()]
    check(not set(lines)-valid and len(lines)==len(set(lines)),'use exact, unique ID URL pairs from verify.py --list')
    import os
    os.umask(0o077)
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(get,lines))
