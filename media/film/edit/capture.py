"""Capture the approved public product, verifying every displayed state through native replay.

Run from the product source checkout with PYTHONPATH=. and the repository test environment.
Supply a verified product Pages tree, or use the still-live version at the exact film source.
"""
from hashlib import sha256
import argparse
from pathlib import Path
import subprocess,json,os
from contextlib import nullcontext
from functools import partial
from urllib.request import urlopen
from playwright.sync_api import sync_playwright,expect
from research.chain.scenarios import cases
from research.chain.publish import local_data
from tests.commitment.check_public import Mounted,PREFIX
from tests.board.check_ui import serve
from wse.records import decode_json

ROOT=Path(__file__).resolve().parents[1]
PROD="4bf05a06ff82df5204fcf3781b820f62c4074ca1"
ART="6e9cbc463bba06cc8aa8b0335ca453ff598629092d97b785740b3380a8edca2e"
SITE="https://andydrewie.github.io/world-standards-engine/"
STATES={"base":("yes",12,12),"tested":("open",15,16),"refused":("no",15,16),"written":("yes",16,16)}
TARGETS={'hero':'#executive','answer':'#answer','assignment':'.assignment','header':'.brief-header','grid':'.brief-grid',
         'reason':'.reason','response':'.switchbar','call':'.call','basis':'.basis','count':'.count',
         'segments':'.segments','pivot':'.pivot','detail':'.brief-detail','question':'#question','consequence':'.conclusions > div:first-child'}
def native(out):
    assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==PROD
    current=cases()
    saved=decode_json(local_data())['examples']
    records={}
    for key,(answer,count,total) in STATES.items():
        run=current[key]
        assert all(run[k]==saved[key][k] for k in ('packet','brief','limits','actions','ledger'))
        report=run['brief']
        assert report['answer']==answer and not any(report['permissions'].values())
        assert report['support']['supported']==count and report['support']['total']==total
        if key in ('refused','written'):
            assert run['packet']['steps'][:-1]==current['tested']['packet']['steps']
        if key=='tested':
            assert run['packet']['steps'][:-2]==current['base']['packet']['steps']
        (out/(key+'.json')).write_text(json.dumps(run['packet'],ensure_ascii=False,indent=2)+'\n')
        records[key]={k:report[k] for k in ['answer','assessment','previous','cutoff','headline','reason','owner','nextStep','fallback','consequence','support','permissions','digest']}
        records[key]['checks']=[{'id':x['id'],'state':x['state']} for x in report['evidence']]
        print(key,report['assessment'],report['headline'],flush=True)
    return records

def capture(page,out,key,lang,record):
    if key=='base':
        page.locator('#work-toggle').press('Enter')
        page.locator('[data-example=base]').press('Enter')
    elif key!='tested':
        page.locator('[data-trial='+key+']').press('Enter')
    card=page.locator('#executive')
    expect(card).to_have_attribute('data-assessment',record['assessment'])
    expect(card).to_have_attribute('data-answer',record['answer'])
    idx=int(lang!='en')
    for k in ('headline','reason','nextStep','fallback','consequence'):
        expect(card).to_contain_text(record[k][idx])
    page.evaluate('window.scrollTo(0,0)')
    page.mouse.move(0,0)
    page.wait_for_function('scrollY===0')
    page.evaluate('document.fonts.ready')
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    bounds={}
    for name,q in TARGETS.items():
        node=page.locator(q).first
        if name=='response' and key=='base':continue
        box=node.bounding_box()
        assert box is not None and box['y']>=0 and box['y']+box['height']<=page.viewport_size['height'],(name,key,box)
        x,y,w,h=[box[k] for k in ['x','y','width','height']]
        bounds[name]=[round(n*2) for n in [x,y,x+w,y+h]]
    f=out/f'{key}-{lang}-{page.viewport_size["width"]}.png'
    page.screenshot(path=f,animations='disabled')
    return dict(image=f.name,branch=key,lang=lang,width=page.viewport_size['width'],scale=2,regions=bounds,sha256=sha256(f.read_bytes()).hexdigest())

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--site',type=Path,help='Unpacked product site including its original manifest')
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    out=args.out
    out.mkdir(exist_ok=True,parents=True)
    scenarios=native(out)
    result=dict(source=PROD,artifact=ART,mode='prepared',scenarios=scenarios,captures=[])
    connection=serve(partial(Mounted,directory=str(args.site))) if args.site else nullcontext(SITE)
    with connection as address,sync_playwright() as pw:
        base=address.rstrip('/')+PREFIX if args.site else SITE
        manifest=decode_json(urlopen(base+'site-manifest.json').read())
        assert manifest['artifactId']==ART and manifest['sourceCommit']==PROD
        browser=pw.chromium.launch(executable_path=os.getenv('WSE_CHROMIUM_BIN'))
        result.update(browser=browser.version,entrySha256=manifest['files']['index.html'])
        for lang in ['en','zh-Hant']:
            for width in [390,1100]:
                page=browser.new_page(viewport={'width':width,'height':1750 if width==390 else 1140},
                    reduced_motion='reduce',device_scale_factor=2)
                for k in STATES:
                    # Every potential reply starts afresh at the tested proposal.
                    response=page.goto(base+'?lang='+lang)
                    assert sha256(response.body()).hexdigest()==result['entrySha256']
                    expect(page.locator('html')).to_have_attribute('data-commit',PROD)
                    expect(page.locator('html')).to_have_attribute('lang',lang)
                    expect(page.locator('#executive')).to_have_attribute('data-answer','open')
                    result['captures'].append(capture(page,out,k,lang,scenarios[k]))
                page.close()
        browser.close()
    (out/'receipt.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
