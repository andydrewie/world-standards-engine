"""Read a bounded set of primary SEC documents, serially, to private temporary memory."""
from pathlib import Path
from urllib.parse import urlparse
import datetime,hashlib,json,os,re,subprocess,sys,time
from verify import load
def fetch(key,url):
    parsed=urlparse(url)
    if parsed.scheme!='https' or parsed.hostname not in ('www.sec.gov','data.sec.gov','www.bis.gov','www.govinfo.gov','www.ecfr.gov'): raise ValueError(url)
    if parsed.username or parsed.password or parsed.port: raise ValueError(url)
    if not re.fullmatch('[a-zA-Z0-9_.-]{1,55}',key):raise ValueError(key)
    if Path(key+'.meta').is_file() or Path(key).exists():return
    args=['curl','--compressed','--silent','--show-error','--proto','=https','--max-time','25','--max-filesize','16500000','-D','-','-o',key,'-w','URLEND%{url_effective} %{http_code} %{content_type}',url]
    x=subprocess.run(args,capture_output=True)
    now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    if x.returncode:
        print(key,'transfer',x.returncode,x.stderr.strip()[:100],flush=True);return
    out,tail=x.stdout.rsplit(b'URLEND',1)
    final,code,media=tail.decode().split(" ",2)
    headers={a.lower().strip():b.strip() for row in out.decode(errors='replace').splitlines() if ':' in row for a,b in [row.split(':',1)] if a.lower().strip() in ('last-modified','etag','date','content-type','age','vary')}
    raw=Path(key).read_bytes()
    rec=dict(id=key,url=url,final=final,status=int(code),observedUtc=now,media=media,headers=headers,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
    Path(key+'.meta').write_text(json.dumps(rec,indent=2)+'\n')
    print(key,code,len(raw),headers.get('last-modified'),flush=True)
    if code!='200' or rec['sha256']!=sources[key]['sha256']:
        print('not matched',key)
        return
    if raw.startswith(b'%PDF'):t=subprocess.run(['pdftotext','-layout','-','-'],input=raw,capture_output=True).stdout.decode('utf-8')
    elif 'html' in media or raw.startswith(b'<DOCUMENT>'):
        from lxml import html
        d=html.fromstring(raw,parser=html.HTMLParser(encoding='utf8'))
        for e in d.xpath('//script|//style|//noscript'):e.drop_tree()
        for e in d.xpath('//div|//p|//li|//br|//tr'):e.tail='\n'+(e.tail or '')
        d.make_links_absolute(final)
        t='\n'.join(' '.join(s.split()) for s in d.text_content().splitlines() if s.strip())
        Path(key+'.links').write_text('\n'.join(' '.join(e.text_content().split())[:110]+' '+str(e.get('href')) for e in d.xpath('//a[@href]')))
    else:return
    Path(key+'.vis').write_text(t)
if __name__=='__main__':
    if not str(Path.cwd()).startswith('/dev/shm/'):raise SystemExit('private temporary memory only')
    os.umask(0o077)
    sources=load('sources.json')['source']|load('controls.json')['source']
    for line in sys.stdin:
        if line.strip():
            key=line.strip()
            if key not in sources:raise SystemExit('unknown source ID')
            fetch(key,sources[key]['url'])
            time.sleep(.35)
