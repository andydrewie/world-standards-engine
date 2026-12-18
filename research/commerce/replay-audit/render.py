"""Local, intercepted Chromium replay of two pinned trees. Run each in a new Python process."""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
import json
import io
import subprocess
import sys
import tarfile
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CASES = (HERE / 'cases.json').read_bytes()
LOCK = '8a7c1dc2657ee6eb96de375e4f28f62d49d936e2073b06e9c2b7c4b496d6f5c3'
if sha256(CASES).hexdigest() != LOCK:
    raise SystemExit('Unexpected case file')
PLAN = json.loads(CASES)
PINS = {'first':PLAN['candidate'], 'second':'c486a8ef3fda762cb765d35325410d5973387d6c',
        'integrated':'d54757a28d6c9746e0cb46a71be182105934143a'}
ORIGIN = 'http://review.invalid/'
# Additional clock tab checks designed after the new evidence was incorporated.
SUPPLEMENT = [
    ('2022-01-01', (), ('J30 ·','B25 ·','JAN26 ·','CT-039 ·')),
    ('2025-01-29', (), ('J30 ·','02:51:24')),
    ('2025-01-30', ('J30 ·','2025-01-31 · 02:51:24'), ('B25 ·',)),
    ('2025-04-09', ('J30 ·',), ('B25 ·','17:22:59','05:22:59')),
    ('2025-04-15', ('B25 ·','2025-04-16 · 05:22:59'), ('C126 ·',)),
    ('2026-01-14', ('JAN26 ·','05:38:15','13:01:00'), ('CT-039 ·',)),
    ('2026-05-21', ('CT-039 ·',), ('RA-KR ·','RA-CN ·')),
    ('2026-05-22', ('RA-KR ·','FD-007'), ('RA-CN ·',)),
    ('2026-06-04', ('RA-KR ·','RA-CN ·','FD-008'), ('DELAY ·',)),
    ('2026-12-04', ('DELAY ·','16:45:13'), ('Q327 ·','RA-B14 ·')),
    ('2026-12-14', ('Q327 ·','RA-B14 ·','23:53:13'), ()),
]


def git(*args):
    return subprocess.check_output(['git', '-C', ROOT, *args])


def tree(revision, target):
    extra = json.loads(git('show', revision + ':research/commerce/replay/lock.json'))
    files = ['wse', 'adapters', 'schemas', 'apps/commerce', 'docs/atlas',
             'research/commerce/nvidia', 'research/commerce/replay',
             *('research/commerce/' + f for f in extra)]
    contents = git('archive', '--format=tar', revision, '--', *files)
    with tarfile.open(fileobj=io.BytesIO(contents), mode='r') as archive:
        if not all(obj.isfile() or obj.isdir() for obj in archive):
            raise ValueError('Archive contains links or special files')
        archive.extractall(target, filter='data')
    sys.path.insert(0, str(target))


def capture(browser, lang, integrated):
    from wse.commerce import interface
    from apps.commerce import presentation
    errors = []
    html = presentation.page(token='X'*32, lang=lang)
    page = browser.new_page(viewport={'width': 1360, 'height': 900}, service_workers='block')
    page.set_default_timeout(5000)
    page.on('pageerror', lambda err: errors.append(str(err)))

    def intercept(route):
        req = route.request
        if req.url == ORIGIN and req.method == 'GET':
            return route.fulfill(content_type='text/html; charset=utf-8', body=html)
        if req.url == ORIGIN+'review' and req.method == 'POST':
            payload = req.post_data_json
            if payload['op'] in ('list', 'history'):
                return route.fulfill(json=interface.run(payload['op'], **payload['args']))
        errors.append('Unexpected resource '+req.url)
        route.abort()

    page.route('**/*', intercept)
    page.goto(ORIGIN+'#history')
    main = page.locator('#main')
    ready = '#main[data-ready="history"][aria-busy="false"]'
    page.wait_for_selector(ready)
    views = []
    cases = list(PLAN['views'])
    if integrated:
        cases += [(day,'regulator','C','time','additional') for day,_,_ in SUPPLEMENT]
    for num, (day, actor, mode, tab, _) in enumerate(cases, 1):
        for key, value in [('desk', actor), ('mode', mode), ('day', day), ('histTab', tab)]:
            if key == 'histTab':
                button = page.locator(f'button[data-val="histTab!{tab}"]')
                if button.get_attribute('aria-pressed') == 'true':
                    continue
                button.click()
            else:
                field = page.locator('#'+key)
                if field.input_value() == value:
                    continue
                if key == 'day':
                    field.evaluate("""(el,v)=>{el.value=v; el.dispatchEvent(new Event('change',{bubbles:true}));}""", value)
                else:
                    field.select_option(value)
            page.wait_for_selector(ready)
        actual = [page.locator('#'+key).input_value() for key in ('day','desk','mode')]
        if actual != [day, actor, mode] or button.get_attribute('aria-pressed') != 'true':
            raise ValueError('Control did not update', actual, day, actor, mode, tab)
        for width, height in [(1360,900), (390,840)]:
            page.set_viewport_size({'width':width,'height':height})
            page.evaluate('document.fonts.ready.then(()=>true)')
            value = ' '.join(main.inner_text().split())
            if errors or page.evaluate('document.documentElement.scrollWidth>window.innerWidth'):
                raise ValueError('Render failure', num, lang, width, errors)
            views.append((num,lang,width,value))
    page.close()
    return views


def run(name):
    from playwright.sync_api import sync_playwright
    with tempfile.TemporaryDirectory() as tmp:
        tree(PINS[name], tmp)
        with sync_playwright() as service:
            browser = service.chromium.launch(executable_path='/usr/bin/chromium', headless=True,
                                              args=['--disable-dev-shm-usage'])
            version = browser.version
            results = [obs for lang in ('en','zh') for obs in capture(browser,lang,name=='integrated')]
            browser.close()
    return {'rev':PINS[name], 'version':version,'views':results}


def inspect(index, lang, value):
    """Post-capture anchors operationalize the textual case questions."""
    def local(en, zh):
        return zh if lang == 'zh' else en

    def require(*words):
        for phrase in words:
            if phrase not in value:
                raise ValueError(index, lang, 'Missing', phrase)

    def forbid(*words):
        for phrase in words:
            if phrase in value:
                raise ValueError(index, lang, 'Unexpected', phrase)

    direct = local('ahead of publication', '尚未公開')
    days = lambda n: str(n)+local(' days',' 天')
    leaks = []
    if index in (1,3,4,5,6,7) and local('four instructions','可重建四項') in value:
        leaks.append('future-count')
    if index in (2,9) and local("direct customer's headquarters",'直接客戶總部') in value:
        leaks.append('future-comparison')
    if index == 9 and 'All numbers below use millions' in value:
        leaks.append('mixed-units')
    if index in (11,12) and local("tomorrow's duty",'次日起適用') in value:
        leaks.append('relative-date')
    if index == 7 and '已收到指令' in value:
        leaks.append('issuer-as-recipient')
    if index == 9 and lang == 'zh' and 'percentage points' in value:
        leaks.append('untranslated-unit')

    if index <= 3:
        forbid('CT-037','h20-notice')
    if index in (1,2):
        require(local('No selected prompt','尚無選定提示') if index == 1 else
                local('No supported calculation','尚無可計算項目'))
    if index in (4,5):
        require('CT-037',local('letter imposes no ban','信函未創設禁令'))
        forbid('h20-notice','h20-duration','h20-estimate',days(69),days(75))
    if index == 5:
        forbid(local('Direct notice, ahead of publication', '已收到指令'))
    if index in (6,7):
        require(direct,'h20-notice',days(69),'2025-01-30 → 2025-04-09')
        forbid('h20-estimate','h20-duration','5,500',days(75))
    if index == 8:
        require(days(75),'2025-01-30 → 2025-04-15','h20-notice','h20-duration','h20-estimate',
                local('No order file','未取得個別訂單'))
        forbid(days(69))
    if index == 9:
        require('962','10.30')
    if index in (10,11,12):
        require('CR-021',local('covered','例外'))
        if local("tomorrow's duty",'次日起適用') not in value:
            require(local('15 January 2026','2026 年 1 月 15 日'))
    if index == 13:
        require('CT-026','controls-warning',local('question mentions','提問中提及'))
        forbid('CT-029')
    if index == 14:
        require('CT-029',local('Counsel describes','法務長提及'),local('uncertainty','不確定性'))
    return leaks


def report(data):
    pages = {(i,l,w):value for i,l,w,value in data['views']}
    extra = SUPPLEMENT if data['rev']==PINS['integrated'] else []
    if len(pages) != 4*(len(PLAN['views'])+len(extra)):
        raise ValueError('Missing cases')
    observed = {}
    fingerprints = {}
    for lang in ('en','zh'):
        texts = []
        for i in range(1,len(PLAN['views'])+1):
            value = pages[i,lang,1360]
            if value != pages[i,lang,390]:
                raise ValueError('Different text at second width',i,lang)
            for issue in inspect(i, lang, value):
                observed.setdefault(issue,{}).setdefault(lang,[]).append(i)
            texts.append(value)
        fingerprints[lang] = sha256('\n'.join(texts).encode()).hexdigest()
        if extra:
            if lang=='zh' and ('直接知悉指令' not in texts[6] or '10.30 個百分點' not in texts[8]):
                raise ValueError('Issuer or unit label')
            clocks = []
            for i,(day,required,forbidden) in enumerate(extra,len(texts)+1):
                text = pages[i,lang,1360]
                if (text!=pages[i,lang,390] or not all(x in text for x in required)
                        or any(x in text for x in forbidden)):
                    raise ValueError(day,lang,'Clock view differs',required,forbidden)
                clocks.append(text)
            fingerprints[lang+'-time'] = sha256('\n'.join(clocks).encode()).hexdigest()
    return dict(revision=data['rev'], chromium=data['version'], captures=len(pages),
                normalizedSha256=fingerprints, findings=observed)


if __name__ == '__main__':
    phase = sys.argv[1]
    answer = report(run(phase))
    baseline = json.loads((HERE / 'rendered.json').read_text())[phase]
    print(json.dumps(answer,ensure_ascii=False,indent=2))
    if answer != baseline:
        raise SystemExit('Capture or browser version differs. Inspect the output.')
