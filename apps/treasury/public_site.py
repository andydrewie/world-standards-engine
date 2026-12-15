"""Build two static, read-only views from an exact set of fictional reviews."""
import json, base64
from hashlib import sha256
from pathlib import Path
from html import escape as E

from datetime import date
from functools import lru_cache
from threading import Lock

_render_lock=Lock()

HERE=Path(__file__).resolve().parent
WSE=HERE.parents[1]
CASES=WSE/'research/treasury/examples'
data={}
receipt=lambda name:data[name+'.result']
options={
    'initial':['14 Dec · Original request','12 月 14 日 · 原始申請'],
    'change':['15 Dec · Payee changed','12 月 15 日 · 變更收款人'],
    'limit':['16 Dec · Advance increased','12 月 16 日 · 提高預付款'],
    'cap':['17 Dec · Reduce to the limit','12 月 17 日 · 降至上限'],
    'original-amount':['17 Dec · First amount','12 月 17 日 · 恢復原金額'],
    'seller':['17 Dec · Original supplier','12 月 17 日 · 改付原供應商'],
    'renewed':['16 Dec · Evidence renewed','12 月 16 日 · 補交新佐證'],
    'conflict':['16 Dec · Legal dispute','12 月 16 日 · 法律意見相左'],
    'withdrawn':['17 Dec · Record withdrawn','12 月 17 日 · 撤回確認'],
    'history':['14 Dec · Seen in the later file','12 月 14 日 · 從新版檔案回看']}
stories={
'initial':['The supplier and the payee are the same. All twelve original checks have support for this instruction. The file can go to the authorized reviewer. No payment follows automatically.',
           '供應商與收款人相同，原先十二項查核均有對應這筆付款的佐證。可送權責人員審查，付款仍須另行核准。'],
'change':['The supplier wants its affiliate paid. Five of the original twelve checks still hold. The other seven need fresh evidence. A callback for the old account tells us nothing about who controls the new one.',
          '供應商要求改付關係企業。原先十二項中，五項仍有佐證，七項須重新核對。之前的回電只能確認舊帳戶。'],
'limit':['The supplier asks the buyer to pay an affiliate. The buyer doubles the advance to USD 50,000. Confirming the account would still leave the buyer USD 10,000 over its limit.',
         '買方原本要付款給供應商，對方要求改付關係企業。買方隨後將預付款加倍。即使新帳戶的佐證全部齊備，總額仍超限。'],
'cap':['The advance fits exactly. The new payee still needs independent confirmation, and counsel must establish whether paying it will settle the debt.',
       '預付款剛好達上限。仍須獨立確認新收款人，並由法務判斷付給對方後，買方的債務能否消滅。'],
'original-amount':['The amount returns to USD 25,000. The changed payee and account remain. The file still needs evidence for those terms.',
                   '預付款恢復為 2.5 萬美元，但收款人和帳戶仍是新的，必須補交對應資料。'],
'seller':['Paying the supplier directly changes the instruction again. The USD 50,000 advance still exceeds the remaining headroom.',
          '改付原供應商會再次變更付款指示。預付 5 萬美元仍超過剩餘額度。'],
'renewed':['This branch keeps the advance at USD 25,000. Further evidence supports payment to the affiliate. The authorized reviewer must still decide.',
           '此方案保留 2.5 萬美元的預付款，新佐證支持改付關係企業。須由權責人員另行決定。'],
'conflict':['Two reviewers disagree on whether paying the affiliate would settle the debt. An explicit dispute can require a hold even when the count of open questions is zero.',
            '兩位審查人對付款給關係企業能否清償債務有不同看法。即使沒有列為待查的問題，明確爭議仍須暫緩。'],
'withdrawn':['The independent account confirmation was withdrawn. Obtain a fresh check through a known channel before referring the proposal again.',
             '獨立帳戶確認已撤回。請先透過已知的可信管道重新查核，再考慮送審。'],
'history':['At that cutoff, a person could review the proposal. This file includes later changes to the recipient and amount. Preserve the earlier finding and obtain a new review before acting.',
           '按當時資訊可送審，但這份檔案另有收款人及金額變更。請保留當時結果，採取行動前先重新審查。']}
labels={'hold-proposal':['Hold the advance','暫緩預付'],'seek-evidence':['Get more evidence','補齊佐證'],
        'human-review':['Refer for review','送交權責人員審查'],'reassess':['Reassess the file','重新審查檔案']}
checks={'matched':['Supported','有佐證'],'conflict':['Disputed','有爭議'],'wrong-scope':['Different terms','不適用於本次條件'],'withdrawn':['Withdrawn','已撤回'],
        'supported':['Supported','有佐證'],'open':['Open','待查'],'block':['Hold','暫緩']}
logo='<svg aria-hidden="true" width="39" viewBox="0 0 44 32"><path d="M3 4 13 27 22 14 31 27 41 4" fill="none" stroke="currentColor" stroke-width="5" stroke-linejoin="round"/><path d="m22 14 9 13L41 4" fill="none" stroke="#bd8642" stroke-width="5" stroke-linejoin="round"/></svg>'
icons={'hold-proposal':'M6 11h10','reassess':'M11 5v6l4 2','seek-evidence':'M11 5v7m0 4v.5','human-review':'M6 11l3 3 7-7'}
@lru_cache
def svg(name):
    raw=(WSE/'docs/media/treasury-flow'/f'{name}-print.svg').read_bytes()
    return 'data:image/svg+xml;base64,'+base64.b64encode(raw).decode()
def money(x):
    if x is None:return t('Unknown','不明')
    d,c=divmod(x,100)
    return f'${d:,}'+(f'.{c:02}' if c else '')
def t(a,b): return (a,b)[lang]
def value(item): return E(item[lang])
def day(iso):
    x=date.fromisoformat(iso)
    if x.month != 12:
        raise ValueError("Update the localized scenario dates")
    return t(f"{x.day} Dec {x.year}",f"{x.year} 年 {x.month} 月 {x.day} 日")
def icon(key):
    return f'<svg aria-hidden="true" width="20" height="20" viewBox="0 0 22 22" fill="none" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round" stroke-width="1.8"><circle cx="11" cy="11" r="9.5"/><path d="{icons[key]}"/></svg>'
def main_view(key):
    r=receipt(key);h=r['handoff'];x=r['exposure'];payment=r['base']['native']['context']['advances'][-1]
    name=value(labels[h]);k=t('Saved cutoff' if r['historicalOnly'] else 'As of','歷史截止日' if r['historicalOnly'] else '審查截至')
    delta=t('Within the gross limit','未超過總額上限')
    if x['limitStatus']=='exceeded':
        delta=t(money(x['minimumExcessMinor'])+' over the limit','超過上限 '+money(x['minimumExcessMinor']))
    entries=[(t('Outstanding','未結清金額'),'existingMinor'),(t('Proposed advance','本次預付'),'advanceMinor'),
             (t('Gross exposure','總曝險'),'grossMinor'),(t('Buyer limit','買方上限'),'limitMinor')]
    rows=''.join(f'<div class="line {"strong" if i=="grossMinor" else ""}"><span>{n}</span><b>{money(x[i])}</b></div>' for n,i in entries)
    data=[(t('Payee','收款人'),E(payment['beneficiaryId'])),(t('Account','帳戶'),E(payment['accountToken'])),
          (t('Instruction','付款指示'),E(payment['instructionRef'])),(t('Scheduled','付款日'),day(r['actionDate']))]
    facts=''.join(f'<div><span>{a}</span><b>{b}</b></div>' for a,b in data)
    return f'''<div class="hero" id="hero-{key}" data-route="{h}">
    <div><div class="flag">{icon(h)} {k} {day(r['cutoff'])}</div><h2>{name}</h2>
    <p class="wording">{value(r["nextStep"])}</p><p class="owner">{t('Next owner','接手人')} · <strong>{value(r['owner'])}</strong></p></div>
    <div class="equation"><div class="line excess">{t('Amounts in USD','單位為美元')}</div>{rows}<div class="line excess">{delta}</div></div>
    <div class="identity">{facts}</div></div>'''
def toggle(key,label):return f'<button class="js" data-key="{key}">{label} →</button>'
directions={
    'hold-proposal':['Keep this proposal on hold. Resolve each blocking reason before a new review.','繼續暫緩提案。逐一處理所有暫緩原因後，才能重新審查。'],
    'seek-evidence':['Obtain the missing evidence and rerun the checks before referral.','請補齊佐證並重跑查核，目前不能送審。'],
    'reassess':['The earlier finding is historical. Obtain the current file and run a new review.','先前結論僅供追溯。請取得最新檔案並重新審查。'],
    'human-review':['The current file can go to the authorized reviewer. That person decides separately.','目前可送交權責人員審查。是否同意，仍由權責人員另行決定。']}
def brief(key):
    r=receipt(key);n=r['base']['native'];x=r['exposure']
    num=len([v for v in n['findings'] if v['evaluation']=='satisfied'])
    hold=t('Required holds','須暫緩的原因')
    line=t(f'The buyer credits {money(x["guaranteeCreditedMinor"])} of the {money(x["claimedGuaranteeMinor"])} guarantee against gross exposure.',
           f'依本買方政策，申報保證 {money(x["claimedGuaranteeMinor"])} 中可抵減總曝險的金額為 {money(x["guaranteeCreditedMinor"])}。')
    later=t('The figures describe the earlier file. Reassess before relying on them.','以下為當時結果，採用前須重審。') if r['historicalOnly'] else ''
    counters=[(t('Original checks supported','原查核有佐證'),f'{num} / 12'),
              (t('Buyer checks supported','買方查核有佐證'),f'{sum(f["state"]=="supported" for f in r["checks"])} / 12'),
              (hold,str(len(r['blocking']))),(t('Open across both sets','待查合計'),str(len(r['open'])))]
    listing=''.join(f'<div class="metric"><span>{a}</span><strong>{b}</strong></div>' for a,b in counters)
    return f'''<div class="cols"><section class="card"><h2>{t("Why this result?","判斷依據")}</h2><p>{value(stories[key])}</p><p class="small">{line}</p>
    <div class="divider"></div><h3>{t('What happens next?','下一步')}</h3>
    <p data-instruction="{r['handoff']}">{value(directions[r['handoff']])}</p>
    <p class="small">{t('This review grants no authority to approve, pay or publish.','WSE 無權核准、執行或發布。')}</p></section>
    <div class="card"><h3>{t("Evidence at the cutoff","截止日的佐證")}</h3>{f'<p>{later}</p>' if later else ''}{listing}<div class="divider"></div>
    <p class="small">{t("One restriction can stop a payment. The gross limit is checked separately.","一項限制就足以暫緩付款。總額上限另行查核。")}</p></div></div>'''
def journey():
    variants=[('initial',t('Review the original instruction','檢視原始指示')),('change',t('See what reopened','看哪些項目須重查')),
              ('limit',t('Review the increase','檢視增加的金額')),('history',t('Compare past and current','比較當時與現在'))]
    others=[('cap',t('Reduce to USD 40,000','降至四萬美元')),('original-amount',t('Restore USD 25,000','恢復為兩萬五千美元')),
            ('seller',t('Compare direct payment','改付供應商的影響'))]
    names=[('renewed',t('Renewed evidence','新佐證')),('conflict',t('Opposing opinions','意見相左')),('withdrawn',t('Confirmation withdrawn','撤回確認'))]
    return f'''<section class="card js gap"><h3>{t('Compare decisions','比較決定')}</h3>
        <div class="actions">{''.join(toggle(k,l) for k,l in variants)}</div><div class="divider"></div>
        <h3>{t('Try three alternatives from the same file','從同一份檔案比較三種方案')}</h3><p>{t('Each starts from the 16 December increase. Changing who gets paid and changing how much is paid have different effects.','三種方案分別從 12 月 16 日的增額提案出發。變更收款人與變更金額的效果不同。')}</p>
        <div class="actions">{''.join(toggle(k,l) for k,l in others)}</div><div class="divider"></div>
        <h3>{t('See how the evidence changes the answer','看佐證如何改變結果')}</h3><p>{t('These branches keep the advance at USD 25,000 and pay the affiliate.','以下方案均預付 2.5 萬美元給關係企業。')}</p>
        <div class="actions">{''.join(toggle(k,l) for k,l in names)}</div></section>'''

def detail(no, question, status, text, refs):
    s=value(checks[status])
    css='block' if status in ['conflict','block'] else 'missing' if status not in ('matched','supported') else ''
    return f'''<details class="rule"><summary><span class="code">{E(no)}</span><strong>{question}<br><em class="{css}">{s}</em></strong></summary>
        <div>{text}<p class="refs">{t('Record references','佐證編號')} · {refs or t('None supplied','未提供')}</p></div></details>'''
def conditions(key):
    r=receipt(key); group=[]
    for f in sorted(r['base']['native']['findings'],key=lambda item:item['locator']):
        seq=f['locator'].split()[0]
        records=f['evidenceReview']['latest']
        refs='<br>'.join(f'{E(tt["ref"])} · {day(tt["recorded"])} · {E(tt["reviewer"])}' for tt in records)
        why = value(f["nextStep"]) if f["nextStep"] else t("The supplied evidence covers the reviewed terms.","所提供的佐證涵蓋這次條件。")
        group.append(detail(seq,value(f['question']),f['evidenceReview']['fit'],f'<p>{why}</p>',refs))
    extras=[]
    for f in r['checks']:
        text=f'<p>{value(f["reason"])}</p><p class="small"><strong>{value(f["owner"])}</strong> · {value(f["nextStep"])}</p>'
        extras.append(detail(f['clause'].split()[-1],value(f['title']),f['state'],text,' · '.join(map(E,f['refs']))))
    requests=[]
    for m in r['followUp']['matters']:
        basis=' · '.join(E(i['clause']) for i in m['reasons'])
        requests.append(f'<li><strong>{value(m["owner"])}</strong><p>{value(m["request"])}</p><div class="code">{basis}</div></li>')
    owner=f'<ol class="steps">{"".join(requests)}</ol>' if requests else ''
    warning=t('Earlier obligations are shown for history only. Obtain the current file.', '以下僅保留當時的查核紀錄。請先取得最新檔案。') if r['historicalOnly'] else t('Open any row for the records and next step. The original questions and the buyer’s policy have separate evidence.', '展開各列可查看紀錄和下一步。原查核問題和買方政策各有自己的佐證。')
    return f'''<div class="stack"><div class="info small">{warning}</div><details class="section" open><summary>{t('Original conditions','原始查核條件')} · 12</summary>
        {''.join(group)}</details><details class="section"><summary>{t('Counterparty and capital','交易對手與資金')} · 12</summary>{''.join(extras)}</details>
        <details class="section"><summary>{t('Requests by owner','後續分工')} · {len(requests)}</summary>{owner or '<p>'+value(r['nextStep'])+'</p>'}</details></div>'''
def download(name, label):
    return f'<button type="button" data-download="{name}">{label} ↓</button>'
def documents(key):
    r=receipt(key);title=t('Read the machine record','查看機器可讀紀錄')
    link1=download(key+'.request',t('Request JSON','輸入 JSON'))
    link2=download(key+'.result',t('Result JSON','結果 JSON'))
    return f'''<section class="card"><h2>{title}</h2>
    <p>{t("Use the outer handoff for the file. The dated status and the underlying review can differ from the present instruction. All three permissions remain false.","請以最外層的 handoff 判讀下一步。當時的 status 或內層審查可能與現在的指示不同。三項權限一律關閉。")}</p>
    <pre tabindex="0" class="gap">{E(json.dumps({k:r[k] for k in ("version","cutoff","status","handoff","historicalOnly","blocking","permissions")},ensure_ascii=False,indent=2))}</pre>
    <div class="actions">{link1}{link2}</div>
    <dl class="gap"><div class="hash"><dt>{t('Request digest','輸入摘要值')}</dt><dd><code>{r["requestSha256"]}</code></dd></div>
    <div class="hash"><dt>{t('Result digest','結果摘要值')}</dt><dd><code>{r["digest"]}</code></dd></div></dl>
    <p class="small">{t('Each digest identifies canonical JSON. The file you save has additional whitespace. Use the matching WSE build and the trusted request to replay the result.','摘要值是針對標準化的 JSON 計算。儲存的檔案另含排版空白。請用相同 WSE 版本和可信輸入重現結果。')}</p>
    <div class="gap"></div><details data-raw="{key}.request"><summary>{t('Inspect the entire request','查看完整輸入')}</summary><pre tabindex="0"></pre></details>
    <details data-raw="{key}.result"><summary>{t('Inspect the entire result','查看完整結果')}</summary><pre tabindex="0"></pre></details></section>'''
def receiving():
    rows=[]
    for daynum in ['16','17']:
        key='receipt.'+daynum
        c=data[key];assert c['savedResultSha256']==receipt('limit')['digest']
        rows.append(f'''<div class="card"><p class="eyebrow">{day(c["reviewedOn"])}</p>
        <h2 class="gap">{value(labels[c['handoff']])}</h2><p>{value(c['nextStep'])}</p>
        <p class="small">{t('Next owner','接手人')} · {value(c['owner'])}</p>
        <div class="actions">{download(key,t('Comparison JSON','比對 JSON'))}</div></div>''')
    return f'''<div class="card"><h2>{t('Can a colleague use yesterday’s answer?','昨天的結果今天還能用嗎？')}</h2>
        <p>{t("On 16 December the buyer proposed raising the advance from <span class='amount'>USD 25,000</span> to <span class='amount'>USD 50,000</span>. Both comparisons use that request, its full result and the same register statement. Only the review day changes.","12 月 16 日，買方提議將預付款從 <span class='amount'>2 萬 5 千美元</span>提高至 <span class='amount'>5 萬美元</span>。兩次交接使用相同的輸入檔、結果與登錄證明，只有核對日不同。")}</p>
        <p class="small" data-desk-guide>{t('Keep both comparisons with the matching request, full result and statement below. For the result of another example, open JSON and choose Result JSON.','請將兩份比對紀錄與下方相符的輸入檔、完整結果及登錄證明一併保存。若要查看其他案例的結果，請到「檔案」下載「結果 JSON」。')}</p></div>
        <div class="modules gap">{''.join(rows)}</div>
        <div class="card warm gap"><h3>{t('The original hold stays on record','原暫緩原因仍保留')}</h3>
        <p>{t('Reassessment keeps the USD 10,000 excess visible. A digest cannot identify the custodian or establish that a newer file does not exist. Obtain the latest records through an independently verified channel.',
               '重審時仍保留超限 1 萬美元的紀錄。摘要值無法驗證保管人的身分，也無法排除另有更新的版本。請透過已獨立確認的管道取得最新資料。')}</p>
        <div class="actions">{download('limit.request',t('Request','輸入檔'))}{download('limit.result',t('Result','結果檔'))}{download('register',t('Statement','登錄證明'))}</div>
        </div>'''
def diagram():
    name='review-'+t('en','zh')
    alt=t('A proposal and its applicable conditions and evidence lead to a dated result. Check freshness before returning an action. Only authorized people decide.',
          '提案、適用條件與佐證形成有截止日期的結果。先確認時效，再交接。由具權限的人作決定。')
    return f'''<section class="card"><h2>{t('How the review works','審查流程')}</h2>
    <p>{t('The diagram follows the 16 December increase. Read the instructions in order. A later change sends the file back for review.', '本圖以 12 月 16 日的增額提案為例。依序判讀各項指示。若後續資料有變，須重新審查。')}</p>
    <picture><source media="(max-width:720px)" srcset="{svg(name+'-small')}"><img alt="{alt}" class="flow" src="{svg(name)}"></picture></section>
    <div class="card gap"><h3>{t('How far does the proof go?','證明涵蓋哪些部分？')}</h3>
    <p>{t('Lean checks the four possible instructions against three supplied flags. Reviewers and other code establish those flags. The check cannot verify real ownership, bank details, legal applicability or willingness to pay.',
    'Lean 依三項輸入狀態驗證四種交接指示。狀態由其他程式及審查人員建立。無法藉此確認實際所有權、銀行資料、法令適用性或付費意願。')}</p></div>'''

REPO="https://github.com/andydrewie/world-standards-engine"
PAGES=("index.html", "zh-Hant.html")
TABS=[
    ("summary",["Brief","摘要"]),
    ("items",["Checks","查核"]),
    ("desk",["Handoff","交接"]),
    ("files",["JSON","檔案"]),
    ("diagram",["Flow","流程"]),
]


def _validated_records():
    # This reader is for the named public teaching files only. Never enumerate user submissions.
    allowed={f"{k}.{kind}" for k in options for kind in ("request","result")}
    allowed.update(("receipt.16","receipt.17","register"))
    manifest={row.split()[1]:row.split()[0] for row in (CASES/"SHA256SUMS").read_text().splitlines()}
    for key in sorted(allowed):
        name=key+".json"
        file=CASES/name
        if file.is_symlink() or sha256(file.read_bytes()).hexdigest()!=manifest[name]:
            raise ValueError(f"Unexpected fictional record {key}")
        data[key]=json.loads(file.read_bytes())
        if key.endswith((".result",".16",".17")):
            r=data[key]
            if r["permissions"]!={"approve":False, "execute":False, "publish":False}:
                raise ValueError("Invalid permissions")
            if key.endswith(".result"):
                request=data[key.split(".")[0]+".request"]
                canonical=json.dumps(request,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()
                if sha256(canonical).hexdigest()!=r["requestSha256"]:
                    raise ValueError("Unmatched request and result")
    return {k:data[k] for k in sorted(allowed)}


def _page(panels, fingerprint):
    code=t("en","zh-Hant")
    other=t("zh-Hant","en")
    atlas=t("../atlas/","../atlas/zh-Hant.html")
    chooser=t("../reviews/","../reviews/zh-Hant.html")
    return f'''<!doctype html>
<html lang="{code}" data-release="{fingerprint}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; script-src 'self'; img-src 'self' data:; form-action 'none'; base-uri 'none'">
<title>{t('Supplier advance','供應商預付款')} · World Standards Engine</title>
<link rel="icon" href="../mark.svg">
<link rel="stylesheet" href="reader.css?v={fingerprint}">
<script defer src="reader-data.js?v={fingerprint}"></script>
<script defer src="reader.js?v={fingerprint}"></script>
</head>
<body>
<header><div class="bar shell">
<a class="logos" href="{chooser}">{logo}<span class="word">World Standards Engine</span></a>
<a href="{PAGES[1-lang]}" lang="{other}" hreflang="{other}" data-language>{t('繁體中文','English')}</a>
</div></header>
<main class="shell">
  <div class="split"><div><p class="eyebrow">{t('Treasury  /  Fictional order 42','資金調度　/　模擬訂單 42')}</p>
    <h1>{t("The payee changed.","收款人換了。")}</h1></div>
    <label class="js">{t('Compare ten saved results','比較十個已存檔的結果')}
      <select>{''.join(f'<option value="{k}" {"selected" if k=="limit" else ""}>{value(row)}</option>' for k,row in options.items())}</select>
    </label></div>
  <div class="info preview">{t('Showing the saved increase only. Reload with JavaScript to compare all ten files.', '目前僅顯示預付款提高的存檔結果。請啟用 JavaScript 並重新載入，以比較十份檔案。')}</div>
  <div class="selected" aria-live="polite" tabindex="-1">{panels['limit'][0]}</div>
  <nav class="js" aria-label="{t("Views","檢視")}">
    {''.join(f'<a href="#{k}" data-tab="{k}">{value(title)}</a>' for k,title in TABS)}
  </nav>
  <div data-content="summary"><div data-item="1">{panels['limit'][1]}</div>{journey()}</div>
  <div data-content="items" hidden data-item="2"></div>
  <div data-content="desk" hidden>{receiving()}</div>
  <div data-content="files" hidden data-item="3"></div>
  <div data-content="diagram" hidden>{diagram()}</div>
  <aside class="card tip gap">
    <h3>{t('What if the board set different limits?', '如果董事會改採另一套限額呢？')}</h3>
    <p>{t('Same supplier, same facts. A stricter mandate changes the next step in four of six files. In two, the hold stays but the reasons change.', '供應商與交易事實相同。採用較嚴的限額後，六份檔案中有四份的下一步改變。其餘兩份仍須暫緩，理由卻不同。')}</p>
    <div class="actions"><a href="{atlas}#mandates">{t('Compare the two mandates','比較兩套限額')}</a>
    <a href="{REPO}/tree/main/research/treasury/mandates">{t('Reproduce the study','重現研究')}</a></div>
  </aside>
  <footer>
    <p>{t('Saved examples only. All data are fictional. WSE cannot authorize payments.', '僅供查看已存檔的模擬案例。資料均為虛構，WSE 無權授權付款。')}</p>
    <div class="actions">
      <a href="{REPO}/blob/main/docs/TREASURY.md">{t('Evaluate a proposal locally','在本機審查提案')}</a>
      <a href="{atlas}">{t('WSE Visual Atlas','WSE 圖解導覽')}</a>
      <a href="{chooser}">{t('All cases','全部案例')}</a>
    </div>
  </footer>
</main>
</body></html>'''


def assets():
    """Return exactly the files served under /treasury/."""
    with _render_lock:
        return _render()


def _render():
    global lang
    records=_validated_records()
    views=[]
    for lang in range(2):
        views.append({key:[main_view(key),brief(key),conditions(key),documents(key)] for key in options})
    files={name:(HERE/"reader"/name).read_bytes() for name in ("reader.css","reader.js")}
    payload=json.dumps([views,records],separators=(",",":"),ensure_ascii=False).replace("<",r"\u003c")
    stamp=sha256(payload.encode()+b"".join(files.values())+Path(__file__).read_bytes()).hexdigest()[:16]
    files["reader-data.js"]=f'const savedReview={{id:"{stamp}",records:{payload}}}\n'.encode()
    for lang,name in enumerate(PAGES):
        files[name]=_page(views[lang],stamp).encode()
    return files
