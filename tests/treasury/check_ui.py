"""Replay the local editor and recipient flow in real Chromium, with no outbound traffic."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from threading import Thread

from playwright.sync_api import sync_playwright, expect

from apps.scope.server import server
from wse import treasury as engine
from wse.records import ROOT, canonical, load
from wse.treasury_examples import example

WIDTHS = (320, 390, 768, 1366)
FILE = ROOT / 'cases/treasury'
PAGES = ('overview', 'terms', 'checks', 'history', 'files')


class Visitor:
    def __init__(self, browser, origin, language, width, captures):
        self.base = origin
        self.lang = language
        self.zh = self.lang == 'zh-Hant'
        self.suffix = '?lang=zh-Hant' if self.zh else ''
        self.width = width
        self.captures = captures
        self.problem = []
        self.destinations = set()
        self.page = browser.new_page(viewport=dict(width=width, height=850), is_mobile=width < 600,
                                     has_touch=width < 600, reduced_motion='reduce',
                                     locale='zh-TW' if self.zh else 'en-US', service_workers='block')
        self.page.set_default_timeout(15000)
        self.page.route("**/*", self.route)
        self.page.on("pageerror", lambda exc: self.problem.append(str(exc)))
        self.page.on("response",self.response)
        self.total = 0
        self.geometry = []

    def response(self, response):
        if response.status >= 400 and not (response.status == 400 and
                                            response.url.endswith(('treasury-open','treasury-recheck','treasury-lab'))):
            self.problem.append([response.status,response.url])

    def route(self, route):
        url = route.request.url
        if not url.startswith(self.base + '/'):
            self.problem.append('Unexpected network request')
            return route.abort()
        self.destinations.add(url.split(self.base)[-1].split('?')[0])
        route.continue_()

    def el(self, where):
        return self.page.locator(where)

    def capture(self, slug, save=True):
        size = self.page.evaluate("""() => {
          const d=document.documentElement;
          const outside=[...document.querySelectorAll('button,input,select,h1,h2,h3,summary,.ledger,.hero,.card,footer,.identity')].filter(x=>{
            const b=x.getBoundingClientRect();
            return b.width>0 && (b.left< -1 || b.right>innerWidth+1);
          }).map(x=>x.id||x.tagName);
          return [d.scrollWidth-innerWidth, outside, d.scrollHeight];
        }""")
        self.geometry.append([slug,*size])
        assert size[0] <= 1 and not size[1], (slug, self.width, size)
        assert not self.problem, self.problem
        if save and self.captures:
            self.page.evaluate('document.fonts.ready')
            self.page.screenshot(full_page=True,path=self.captures / f'{self.lang}-{self.width}-{slug}.png')

    def nav(self, name):
        self.el(f'#views [data-do="tab-{name}"]').click()
        expect(self.el(f'#views [aria-current="page"]')).to_have_attribute("data-do",f'tab-{name}')

    def run(self, operation, endpoint='treasury-lab', status=200):
        with self.page.expect_response(self.base+'/api/'+endpoint) as reply:
            operation()
        response = reply.value
        assert response.status == status,(self.width,self.lang,response.status,response.text()[:200])
        assert response.headers['cache-control']=='no-store'
        self.total += 1
        if status != 200:
            expect(self.el('#error')).to_be_visible()
            expect(self.el('#outcome')).to_be_hidden()
            if endpoint != 'treasury-recheck':
                expect(self.el('#notice')).to_have_text('')
                assert not any(label in self.el('main').aria_snapshot() for label in
                               ('Refer for review', '送交權責人員審查', 'Hold the advance', '暫緩預付'))
            return response.json()
        data=response.json()
        r=data['result'] if endpoint!='treasury-recheck' else data
        expect(self.el('#outcome')).to_be_visible()
        if endpoint!='treasury-recheck':
            expect(self.el('#work')).not_to_have_attribute("inert","")
        expect(self.el('#outcome .hero')).to_have_attribute('data-state',r['handoff'])
        expect(self.el('#outcome')).to_be_focused()
        expect(self.el('#error')).to_be_hidden()
        assert not any(r['permissions'].values())
        return data

    def case(self,name):
        return self.run(lambda:self.el('#sample').select_option(name))

    def start(self):
        chooser='/reviews/'+('zh-Hant.html' if self.zh else '')
        self.page.goto(self.base+chooser)
        expect(self.el('#supplier-review')).to_be_visible()
        d=self.run(self.el('#supplier-review').click)
        expect(self.el('html')).to_have_attribute('lang',self.lang)
        assert d["input"]==example("limit")
        assert d['result']['exposure']['minimumExcessMinor']==1000000
        expect(self.el('.identity')).to_contain_text("affiliate-39")
        assert self.el('.identity').bounding_box()['y']<850
        expect(self.el('.ledger')).to_contain_text("$110,000")
        expect(self.el('.ledger')).to_contain_text("$10,000")
        assert self.el('.hero .owner').inner_text().endswith(d['result']['owner'][int(self.zh)])
        self.capture('overview')
        for key in PAGES[1:]:
            self.nav(key)
            self.capture(key, self.width in (390,1366))
        self.nav('checks')
        self.el('#panel details').evaluate_all('nodes=>nodes.forEach(el=>{el.open=true})')
        self.capture('all-details',False)
        self.nav('files')
        assert self.el('.save-options button').evaluate_all(
            'nodes => nodes.every(n=>n.scrollWidth <= n.clientWidth + 1 && n.offsetHeight < 60)')
        return d

    def save(self,selector):
        with self.page.expect_download() as action:
            self.el(selector).click()
        return action.value.path().read_bytes()

    def pending_file(self, body):
        # A language change must never count as permission to reuse the old instruction.
        name = '預付款-<draft>&-' + 'revision-07-' * 4 + 'request.json'
        field = self.el('#open-form input')
        field.set_input_files(dict(name=name, mimeType='application/json', buffer=body))
        for lang in (self.lang, 'en' if self.zh else 'zh-Hant', self.lang):
            if self.el('html').get_attribute('lang') != lang:
                self.el('#language').press('Enter')
            expect(self.el('html')).to_have_attribute('lang',lang)
            expect(self.el('#new-file')).to_be_visible()
            expect(self.el('#outcome')).to_be_hidden()
            expect(self.el('#saved-copy')).to_be_hidden()
            expect(self.el('[data-do="download-result"]')).to_be_hidden()
            expect(self.el('#sample')).to_be_disabled()
            expect(self.el('#views button:enabled')).to_have_count(0)
            expect(self.el('#open-form .file-name')).to_have_text(name)
            expect(self.el('#open-form draft')).to_have_count(0)
            assert field.evaluate('e=>e.files[0].size') == len(body)
            assert self.page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
            tree = self.el('main').aria_snapshot()
            assert all(s not in tree for s in ('Refer for review','送交權責人員審查','Hold the advance','暫緩預付'))

    def downloads(self, data):
        body=self.save('[data-do="download-input"]')
        result=self.save('[data-do="download-result"]')
        assert json.loads(body)==data['input']
        assert json.loads(result)==data['result']
        command=[sys.executable,"-m","wse.treasury","-"]
        executed=subprocess.run(command, input=body,capture_output=True,cwd=ROOT,check=True)
        assert canonical(json.loads(executed.stdout))==canonical(json.loads(result))
        self.pending_file(body)
        read=self.run(self.el('#open-form button').click,'treasury-open')
        assert read['result']==data['result']
        expect(self.el('#sample')).to_be_enabled()
        expect(self.el('#views button:enabled')).to_have_count(len(PAGES))
        return body,result

    def scenarios(self):
        r=self.case('change')
        assert len(r['comparison']['retained'])==5 and len(r['comparison']['reopened'])==7
        assert r['result']['handoff']=='seek-evidence'
        self.capture('payee')
        r=self.case('renewed')
        assert r['result']['handoff']=='human-review'
        self.capture('supported',False)
        r=self.case('withdrawn')
        assert r['result']['open']==['wse-advance.account']
        r=self.case('conflict')
        assert r['result']['blocking']==['wse-advance.discharge']
        assert ('須另行授權' if self.zh else 'Separate authorization required') not in self.el('#panel').inner_text()
        self.capture('conflict')
        self.el('[data-do="find-wse-advance.discharge"]').click()
        row=self.el('details[data-id="wse-advance.discharge"]')
        expect(row).to_contain_text("counsel-2")
        expect(row).to_contain_text("reviewer-3")
        self.capture('conflict-records')
        r=self.case('limit')
        self.nav("history")
        self.el('[data-day="2026-12-14"]').focus()
        old=self.run(lambda:self.page.keyboard.press('Enter'))
        assert old['result']['status']=='human-review' and old['result']['handoff']=='reassess'
        expect(self.el('#terms-form')).to_have_count(0)
        self.nav("overview")
        assert ('須另行授權' if self.zh else 'Separate authorization required') not in self.el('#panel').inner_text()
        self.capture('historical')
        self.nav("history")
        again=self.run(self.el('[data-day="2026-12-16"]').click)
        assert again['result']==r['result']

    def edits(self):
        for key, label, expected in [('cap','seek-evidence',10000000),('original-amount','seek-evidence',8500000),
                                     ('seller','hold-proposal',11000000)]:
            self.nav('terms')
            changed=self.run(self.el(f'[data-do="branch-{key}"]').click)
            assert changed['result']['handoff']==label
            assert changed['result']['exposure']['grossMinor']==expected
            if key=='cap':
                self.capture('cap')
                self.el('[data-do="tasks"]').click()
                expect(self.el('#worklist summary').first).to_be_focused()
                self.capture('tasks')
            self.page.once('dialog',lambda d:d.accept())
            back=self.run(self.el('[data-do=undo]').click,'treasury-open')
            assert back['input']==example('limit')
        self.nav('terms')
        v=self.el('#terms-form [name="advanceMinor"]')
        v.fill('0')
        expect(self.el('#outcome .hero')).to_have_count(0)
        self.el('#terms-form button').click()
        expect(self.el('#error')).to_be_visible()
        expect(self.el('#work')).to_be_hidden()
        expect(self.el('#notice')).to_have_text('')
        self.el('#error [data-do=dismiss]').click()
        expect(self.el('#notice')).to_contain_text('草稿' if self.zh else 'Draft')
        v.fill('40000.01')
        self.page.once('dialog',lambda d:d.dismiss())
        self.el('#language').click()
        expect(v).to_have_value('40000.01')
        d=self.run(self.el('#terms-form button').click)
        assert d['result']['exposure']['minimumExcessMinor']==1
        expect(self.el('.ledger')).to_contain_text('$0.01')
        self.page.once('dialog',lambda d:d.accept())
        self.case('initial')
        self.nav('checks')
        self.el('[data-id="wse-advance.account"] summary').first.click()
        self.el('[data-do="note-wse-advance.account"]').click()
        self.el('#note-form [name=scope]').select_option('yes')
        self.el('#note-form [name=evidence]').select_option('no')
        self.el('#note-form [name=reviewer]').fill('reviewer-3')
        self.el('#note-form [name=ref]').fill('callback-17')
        reviewed=self.run(self.el('#note-form button').click)
        assert 'wse-advance.account' in reviewed['result']['blocking']
        self.page.once('dialog',lambda d:d.accept())
        self.case('change')
        self.case('initial')
        self.nav('checks')
        self.el('#record-controls>summary').click()
        self.el('#controls-form [name=v3]').select_option('1')
        restricted=self.run(self.el('#controls-form button').click)
        assert 'party-account' in restricted['result']['blocking']
        self.nav('checks')
        self.el('#record-controls>summary').click()
        self.el('#controls-form [name=v3]').select_option('0')
        positive=self.run(self.el('#controls-form button').click)
        assert 'party-account' in positive['result']['blocking']
        expect(self.el('[data-do=undo]')).to_have_count(0)
        self.capture('preserved-refusal')

    def recovery(self):
        # Preserve current revision warnings even when the file matches an older packet.
        self.page.once('dialog',lambda d:d.accept())
        self.case('withdrawn')
        self.case('initial')
        self.nav('history')
        self.el('#register-form select').select_option('newer')
        outcome=self.run(self.el('#register-form button').click)
        assert outcome['result']['handoff']=='reassess'
        for key in PAGES:
            self.nav(key)
            expect(self.el('[data-do=undo]')).to_have_count(0)
            expect(self.el('#register-form')).to_have_count(0)
            expect(self.el('#outcome .hero')).to_have_attribute('data-state','reassess')
        self.capture('newer-file')
        self.page.once('dialog',lambda d:d.accept())
        self.case('renewed')
        self.nav('files')
        # Retain the previous answer only after a deliberate return.
        self.pending_file((FILE/'limit.json').read_bytes())
        self.el('#open-form input').set_input_files([])
        for _ in range(2):
            self.el('#language').press('Enter')
            expect(self.el('#open-form .file-name')).to_have_count(0)
            expect(self.el('#new-file')).to_be_visible()
            expect(self.el('#outcome')).to_be_hidden()
            expect(self.el('#saved-copy')).to_be_hidden()
            expect(self.el('#sample')).to_be_disabled()
        self.pending_file((FILE/'limit.json').read_bytes())
        self.el('#new-file button').click()
        expect(self.el('#open-form input')).to_have_value('')
        expect(self.el('#sample')).to_be_enabled()
        expect(self.el('#views button:enabled')).to_have_count(len(PAGES))
        expect(self.el('#saved-copy')).to_be_visible()
        for malformed in (b'{}', b'{"x":1,"x":2}', b'\xff'):
            self.el('#open-form input').set_input_files(dict(name='bad.json',mimeType='application/json',buffer=malformed))
            self.run(self.el('#open-form button').click, 'treasury-open',status=400)
            expect(self.el('#work')).to_be_hidden()
            expect(self.el('[data-do="download-result"]')).to_be_hidden()
            expect(self.el('#open-form input')).to_have_value('')
            self.capture('rejected',malformed==b'{}')
            self.el('#error [data-do=dismiss]').click()
            expect(self.el('#outcome .hero')).to_have_attribute('data-state','human-review')
            expect(self.el('#notice')).to_contain_text('送交權責人員審查' if self.zh else 'Refer for review')
        self.el('#language').click()
        expect(self.el('html')).not_to_have_attribute("lang",self.lang)
        self.el('#language').click()
        expect(self.el('html')).to_have_attribute("lang",self.lang)
        # A register warning can never be lost through an earlier cutoff.
        self.nav('history')
        self.el('#register-form select').select_option('unknown')
        self.run(self.el('#register-form button').click)
        for dt in ('2026-12-14','2026-12-16'):
            d=self.run(self.el(f'[data-day="{dt}"]').click)
            assert 'register-unknown' in d['result']['staleReasons'] and d['result']['handoff']=='reassess'
        self.nav('files')
        expect(self.el('#receiver-link')).to_have_attribute('href','receive.html'+self.suffix)

    def recipient(self,original=None,saved=None):
        self.page.goto(self.base+'/treasury/receive.html'+self.suffix)
        expect(self.el('#receiver h2')).to_have_count(3)
        expect(self.el('main aside')).to_have_count(0)
        self.capture('recipient')
        endpoint='treasury-recheck'
        for day,expectation in [('2026-12-16','hold-proposal'),('2026-12-17','reassess')]:
            o=self.run(self.el(f'[data-test-day="{day}"]').click,endpoint)
            assert o['handoff']==expectation and o['blocking']==['gross-limit']
            expect(self.el('[data-test-day][aria-current=date]')).to_have_attribute('data-test-day',day)
            expect(self.el('.identity')).to_contain_text('affiliate-39')
            expect(self.el('.identity')).to_contain_text('vault-02')
            expect(self.el('.identity')).to_contain_text('payment-v2')
            expect(self.el('.ledger')).to_contain_text('$10,000')
            expect(self.el('.ledger')).not_to_contain_text('至少' if self.zh else 'At least')
            self.el('#outcome summary').click()
            assert self.el('#outcome .hash').all_text_contents()==[
                o[k] for k in ('fileSha256','requestSha256','savedResultSha256','statementSha256','digest')]
            self.capture('date-'+day, self.width in (390,1366))
        if not original: return
        def upload(field,data):
            self.el(f'input[name={field}]').set_input_files(dict(name=field+'.json',mimeType='application/json',buffer=data))
            expect(self.el('#outcome')).to_be_hidden()
        upload('request',original)
        expect(self.el('[data-test-day][aria-current=date]')).to_have_count(0)
        upload('saved',saved)
        check=self.el('#check-form button')
        first=self.run(check.click,endpoint)
        assert first['handoff']=='reassess' and 'no-independent-statement' in first['staleReasons']
        upload('statement',(FILE/'register.json').read_bytes())
        self.el('#language').click()
        self.el('#language').click()
        expect(self.el('#check-form .file-name')).to_have_text(['request.json','saved.json','statement.json'])
        expect(self.el('[name=on]')).to_have_value('2026-12-16')
        matched=self.run(check.click,endpoint)
        assert matched['handoff']=='hold-proposal' and not matched['historicalOnly']
        assert json.loads(self.save('#save-check'))==matched
        upload('saved',canonical({**json.loads(saved),'blocking':[]}))
        self.run(check.click,endpoint,400)
        expect(self.el('#save-check')).to_have_count(0)
        upload('saved',saved)
        upload('statement',b'{"x":1,"x":2}')
        self.run(check.click,endpoint,400)
        upload('statement',b'null')
        self.run(check.click,endpoint,400)
        self.el('input[name=statement]').set_input_files([])
        expect(self.el('#check-form .file-name')).to_have_text(['request.json','saved.json'])
        expect(self.el('#outcome')).to_be_hidden()

    def finish(self):
        assert not self.problem,self.problem
        report=dict(lang=self.lang,width=self.width,requests=self.total,paths=sorted(self.destinations),
                    geometry=self.geometry,problems=self.problem)
        self.page.close()
        return report


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--captures',type=Path)
    parser.add_argument('--one',nargs=2,metavar=('LANG','WIDTH'))
    args=parser.parse_args()
    if args.captures:args.captures.mkdir(exist_ok=True,parents=True)
    specs=[(lang,width) for lang in ('en','zh-Hant') for width in WIDTHS]
    if args.one:specs=[(args.one[0],int(args.one[1]))]
    reports=[]
    with server(0,decisions=True) as http, sync_playwright() as pw:
        t=Thread(target=http.serve_forever,daemon=True)
        t.start()
        origin=f'http://127.0.0.1:{http.server_port}'
        browser=pw.chromium.launch(executable_path=os.environ.get('WSE_CHROMIUM_BIN'))
        try:
            for lang,width in specs:
                user=Visitor(browser,origin,lang,width,args.captures)
                initial=user.start()
                if width in (390,1366) or args.one:
                    files=user.downloads(initial)
                    user.scenarios()
                    user.edits()
                    user.recovery()
                    user.recipient(*files)
                else:
                    user.recipient()
                reports.append(user.finish())
                print(lang,width,len(user.geometry),"layout checks,",user.total,"local requests",flush=True)
        finally:
            browser.close()
            http.shutdown()
            t.join(timeout=2)
    if args.captures:
        (args.captures/'checks.json').write_text(json.dumps(reports,indent=2,ensure_ascii=False)+'\n')
    print('All editor and recipient checks passed. No off-origin requests.')


if __name__=='__main__':
    main()
