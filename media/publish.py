"""Stage this film alongside the exact, verified product Pages tree. No network writes."""
from hashlib import sha256
import argparse
import json
from pathlib import Path
import re
import shutil
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT=Path(__file__).resolve().parent
PRODUCT='4bf05a06ff82df5204fcf3781b820f62c4074ca1'
ART='6e9cbc463bba06cc8aa8b0335ca453ff598629092d97b785740b3380a8edca2e'
PREVIOUS='7ee3b13d3198fbaa12d52d90bfa857444dea3728'
DESCRIPTION='site-manifest.json'

def digest(data):
    return sha256(data).hexdigest()

def canonical(data):
    return json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()

def stage(old, output, dist, sha):
    if not re.fullmatch('[0-9a-f]{40}',sha):
        raise ValueError('Expected the forty-digit production source revision')
    previous=json.loads((old/DESCRIPTION).read_bytes())
    assert previous['artifactId']==ART==digest(canonical(previous['files']))
    assert previous['sourceCommit']==PRODUCT
    output.mkdir(parents=True)
    for name,value in previous['files'].items():
        data=(old/name).read_bytes()
        assert digest(data)==value,name
        target=output/name
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(data)

    # Leave prepared decisions, standalone files and embedded links at the product source.
    home=output/'index.html'
    needle='<a class="button quiet" href="#intro">'
    watch='<a id="watch-film" class="button quiet" href="film/${t("","?lang=zh-Hant")}">${t("Watch One Change · 1 min","看短片《一項變更》· 1 分鐘")}</a>'
    assert home.read_text().count(needle)==1
    home.write_text(home.read_text().replace(needle,watch+'\n      '+needle))
    for doc,language,label in [('index.html','','Watch One Change · 1 min'),
                               ('zh-Hant.html','?lang=zh-Hant','看短片《一項變更》· 1 分鐘')]:
        page=output/'reviews'/doc
        needle='</div>'
        content=page.read_text()
        assert content.index('class="hero"')<content.index(needle)
        page.write_text(content.replace(needle,f' · <a href="../film/{language}">{label}</a>'+needle,1))

    new=output/'film'
    new.mkdir()
    for name in ('index.html','player.css','player.js'):
        shutil.copyfile(ROOT/'player'/name,new/name)
    for directory,names in [('posters',('portrait.jpg','landscape.jpg')),
                            ('captions',('en.vtt','zh-Hant.vtt','en.srt','zh-Hant.srt'))]:
        for name in names:
            shutil.copyfile(ROOT/'film'/directory/name,new/name)
    receipt=ROOT/'film/records/render.json'
    records=json.loads(receipt.read_bytes())
    assert records['source']==PRODUCT
    for name,stream in records['distributions'].items():
        assert re.fullmatch(r'(landscape|portrait)(-en|-zh-Hant)?\.mp4',name)
        assert digest((dist/name).read_bytes())==stream['sha256']
        shutil.copyfile(dist/name,new/name)
    assert len(records['distributions'])==6

    # Only include inventoried public assets. Never sweep a work directory into the ZIP.
    index=ROOT/'film/records/files.json'
    with ZipFile(new/'source.zip','w') as archive:
        for name,value in sorted({**json.loads(index.read_bytes()),'records/files.json':digest(index.read_bytes())}.items()):
            assert not Path(name).is_absolute() and '..' not in Path(name).parts
            data=(ROOT/'film'/name).read_bytes()
            assert digest(data)==value,name
            item=ZipInfo('film/'+name,(2026,12,13,0,0,0))
            item.external_attr=(0o100755 if name.endswith('.sh') else 0o100644)<<16
            archive.writestr(item,data,compress_type=ZIP_DEFLATED,compresslevel=6)
    (new/'release.json').write_bytes(canonical(dict(sourceCommit=sha,productSourceCommit=PRODUCT,
        productArtifact=ART,productPages=PREVIOUS,files={p.name:digest(p.read_bytes()) for p in new.iterdir()})))
    files={p.relative_to(output).as_posix():digest(p.read_bytes()) for p in output.rglob('*') if p.is_file()}
    changed={p for p,h in previous['files'].items() if files[p]!=h}
    assert changed=={'index.html','reviews/index.html','reviews/zh-Hant.html'}
    manifest={**previous,'model':'public-site/4','sourceCommit':sha,'priorArtifactId':ART,'priorSourceCommit':PRODUCT,
              'productSourceCommit':PRODUCT,'priorPagesCommit':PREVIOUS,'routes':previous['routes']+['/film/'],
              'files':files,'artifactId':digest(canonical(files))}
    (output/DESCRIPTION).write_bytes(canonical(manifest))
    print('Files',len(files),'artifact',manifest['artifactId'],'editable ZIP',files['film/source.zip'])

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('product','output','dist'):parser.add_argument(name,type=Path)
    parser.add_argument('revision')
    args=parser.parse_args()
    stage(args.product,args.output,args.dist,args.revision)
