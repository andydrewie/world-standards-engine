"""Build the offline executive brief from the recorded decision experiment."""
import argparse
import json
from datetime import date
from hashlib import sha256
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REPORT = ROOT / "runs/decision/report.html"
REPO = "https://github.com/andydrewie/world-standards-engine"
BRANCH = "codex/decision-test"
STUDY = f"{REPO}/tree/{BRANCH}/research/decision"
FILES = f"{REPO}/blob/{BRANCH}/research/decision"
STEPS = {"0": 0, "100": 1, "1000": 10, "10000": 100}

# Interpretations are deliberately separate from the policy, results and source records.
CASES = {
    "A": {
        "name": "TSMC", "topic": "Equipment",
        "question": "Connect the new tool to production?",
        "basis": "TSMC described how viruses could interrupt production. Its risk filing and quarterly outlook "
                 "gave no test result for this tool. NIST offered voluntary guidance. Adoption was unknown.",
        "later": "TSMC said a tool installed on 3 August was connected without prior isolation and confirmation "
                 "that it was virus-free. An infection disrupted production.",
        "limit": "The proposed test addresses the step TSMC described. We cannot tell whether it would have caught the problem.",
        "before": [("tsmc-risk", "20-F · p. 7"), ("tsmc-guidance", "Q3 outlook"),
                   ("nist-53-r4", "NIST · CM-3(2), CM-4(1)", 225), ("nist-csf-11", "CSF 1.1 · PR.DS-6", 40)],
        "after": [("tsmc-initial", "5 Aug update"), ("tsmc-revision", "6 Aug · item 1"),
                  ("tsmc-loss", "Q3 accounts · Note 38", 64)],
    },
    "B": {
        "name": "UMC", "topic": "Design rights",
        "question": "Use third-party inputs in a memory design?",
        "basis": "UMC disclosed joint rights in technology developed with its research partner. "
                 "The filing supplied neither an inventory of third-party inputs nor permission to use each in the draft.",
        "later": "The US Justice Department reported a guilty plea and use of a Micron trade secret despite an earlier "
                 "detection. UMC dated a draft input to August 2016 and denied onward transfer to Jinhua.",
        "limit": "A separate reviewer would need to see the warning in time and have authority to stop use. "
                 "The timing of the override is unknown.",
        "before": [("rights-umc:3", "25 May 2016 · 6-K, Exhibit 99.11")],
        "after": [("rights-umc:0", "US DOJ · plea and sentence"), ("rights-umc:1", "UMC · Exhibit 99.1")],
    },
    "C": {
        "name": "Mailiao", "topic": "Trial date",
        "question": "Plan around a later desalination trial date?",
        "basis": "Formosa reported 96% construction and outstanding filter media. Approval for October "
                 "concerned construction only. A July request through April 2026 was pending. The public file lacked signed terms.",
        "later": "Taiwan’s environment ministry said trials remained incomplete on 31 October 2024. It reported refusing "
                 "a September application and imposing a fine on Formosa Petrochemical on 8 April 2025.",
        "limit": "The link between the September and July requests is unresolved. Neither a safe acceleration nor a way "
                 "to avoid the fine has been established.",
        "before": [("pre95", "EMA 95 · B44", 190), ("pre96", "EMA 96 · G3, G11–13", 373),
                   ("issuer23", "FPCC · p. 49", 50)],
        "after": [("ministry", "Ministry statement · ¶¶ 2–3")],
    },
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def stamp(day):
    d = date.fromisoformat(day)
    month = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[d.month - 1]
    return f'<time datetime="{d}">{d.day} {month} {d.year}</time>'


def anchor(url, label):
    return f'<a href="{escape(url)}">{escape(label)}</a>'


def links(sources, refs):
    items = []
    for key, label, *page in refs:
        url = sources[key]["url"] + (f"#page={page[0]}" if page else "")
        items.append(anchor(url, label))
    return '<p class="links">' + " ".join(items) + "</p>"


def choices(group, legend, labels):
    controls = "".join(
        f'<label><input type="radio" name="{group}" value="{value}"'
        f' aria-controls="{group}-{value}"{" checked" if i == 0 else ""}>{label}</label>'
        for i, (value, label) in enumerate(labels.items())
    )
    return f'<fieldset class="{group}"><legend class="sr">{legend}</legend>{controls}</fieldset>'


def scenario(key, row, design, policy, sources):
    info = CASES[key]
    before, after = row["before"], row["after"]
    if before["status"] != "review-required" or before["net"] is not None or row["attributedSavings"] is not None:
        raise ValueError(f"Revisit interpretation and attribution for {key}")
    if before["cutoff"] != design["cutoff"] or set(before["sources"]) != {r[0] for r in info["before"]}:
        raise ValueError(f"Recheck the evidence window for {key}")
    for source, (_, receipt) in before["sources"].items():
        if sources[source]["sha256"] != receipt:
            raise ValueError(f"Source changed for {source}")
    checks = []
    for check, result in zip(policy["checks"], before["checks"], strict=True):
        if (result["id"], result["fit"], result["state"]) != (check["id"], "missing", "unknown"):
            raise ValueError(f"Revisit the open questions for {key}")
        checks.append(f'<div><dt>{escape(check["owner"][0])}</dt><dd>{escape(check["ask"][0])}</dd></div>')
    amount_label = {"cost of revenue": "Cost of revenue", "fine imposed": "Fine reported"}[after["kind"]]
    return f"""
<article id="case-{key}" class="case-view" aria-labelledby="title-{key}">
  <div class="before">
    <div>
      <p class="eyebrow">{key} &nbsp; {info['name']} &nbsp; / &nbsp; Public by {stamp(before['cutoff'])}</p>
      <h2 id="title-{key}">{info['question']}</h2>
      <p class="date">Proposed for {stamp(design['date'])} · Taiwan</p>
      <p>{info['basis']}</p>
      {links(sources, info['before'])}
    </div>
    <div class="advice">
      <p class="eyebrow">Review required &nbsp; / &nbsp; WSE proposal</p>
      <p class="call">{escape(policy['available'][0])}</p>
      <dl>{''.join(checks)}</dl>
    </div>
  </div>
  <details>
    <summary><span class="reveal">Reveal what happened</span><span class="close">Hide later evidence</span>
      <span class="sr"> for {info['name']}</span></summary>
    <div class="after">
      <div>
        <p class="eyebrow">Later account &nbsp; / &nbsp; {stamp(after['known'])}</p>
        <p>{info['later']}</p>
        {links(sources, info['after'])}
      </div>
      <div>
        <p class="eyebrow">{amount_label} &nbsp; / &nbsp; {stamp(after['amountKnown'])}</p>
        <p class="amount">{after['currency']} {after['amount']:,}</p>
        <p>{info['limit']}</p>
      </div>
    </div>
  </details>
</article>"""


def signed(amount):
    value = int(amount)
    sign = "−" if value < 0 else "+"
    return f'<strong class="{"loss" if value < 0 else "gain"}">{sign}{abs(value):,}</strong>'


def economics(history):
    # Only display evaluated points. Neither Python nor the browser estimates a prevention rate.
    labels = {k: f"{pp} pp" for k, pp in STEPS.items()}
    rows, nets = [], []
    for key, info in CASES.items():
        event, model = history[key]["after"], history[key]["sensitivity"]
        name = info["name"]
        threshold = escape(model["thresholdPP"])
        if model["feasibility"] == "impossible":
            threshold = f'<b class="loss">{threshold} pp · impossible</b>'
        else:
            threshold += " pp"
        values = "".join(
            f'<td class="step-view" data-label="{pp} pp">{signed(model["netByBps"][k])}</td>'
            for k, pp in STEPS.items()
        )
        rows.append(f"""<tr><th scope="row">{name} · {event['currency']}</th>
          <td data-label="Reported amount">{event['amount']:,}</td>
          <td data-label="Assumed cost">{model['allIn']:,}</td>
          <td data-label="Break-even">{threshold}</td>{values}</tr>""")
    for k, pp in STEPS.items():
        nets.append(f'<th scope="col" class="step-view" id="step-{k}">Net at {pp} pp</th>')
    return f"""
<section id="cost">
  <p class="eyebrow">02 &nbsp; / &nbsp; Business case</p>
  <h2>How much risk would the review have to remove?</h2>
  <p class="deck">Use the later expense or fine as an example of what a similar event might cost.
  The review breaks even when the expected loss avoided covers its assumed cost, including delay.</p>
  <p><strong>Conditional net</strong> = reported amount × (drop in percentage points ÷ 100) − assumed cost</p>
  <div class="switch">
    <div><strong>Assumed drop in risk</strong><p class="small">Percentage points (pp) beyond existing controls</p></div>
    {choices('step', 'Assumed absolute risk reduction in percentage points', labels)}
  </div>
  <table class="money">
    <caption class="sr">Conditional net by case, in the currency shown</caption>
    <thead><tr><th scope="col">Case · currency</th><th scope="col">Reported amount</th>
      <th scope="col">Assumed cost</th><th scope="col">Break-even</th>{''.join(nets)}</tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table>
  <p class="lesson"><strong>Mailiao cannot break even on the fine alone.</strong> Even eliminating the entire risk
  leaves a shortfall. At zero effect every case loses the full cost. Safety and legal obligations still apply.</p>
  <p class="small">The drop cannot exceed the starting risk. Neither was measured. The 100 pp case is a mathematical ceiling.
  The costs are illustrative and payment of either fine is unverified. No savings are attributed to WSE.</p>
</section>"""


def comparison(data, marks):
    advice, trial = data["advice"], data["revision"]
    rows = []
    for arm, label in (("public", "Model alone"), ("assisted", "Model + WSE")):
        group = advice[arm]
        for agent, cells in group["scores"].items():
            if any(marks[agent][k]["commitment"][0] != 1 or cells[k]["errors"] for k in CASES):
                raise ValueError("Reassess advice and commitments")
            scores = "".join(f'<td>{cells[k]["earned"]}</td>' for k in CASES)
            total = sum(cell["earned"] for cell in cells.values())
            rows.append(f'<tr><th scope="row">{label} · {agent}</th>{scores}<td><b>{total}/15</b></td></tr>')

    def score(group):
        return f"{group['earned']}/{group['possible']}"

    return f"""
<section id="comparison">
  <p class="eyebrow">03 &nbsp; / &nbsp; Independent machine review</p>
  <h2>Did WSE change the advice?</h2>
  <p class="deck">The models advised holding off in every case, with and without WSE. The assisted replies
  were more specific about what the team should verify.</p>
  <div class="scores">
    <div><span>Model alone</span><strong>{score(advice['public'])}</strong></div>
    <div><span>Model + WSE</span><strong>{score(advice['assisted'])}</strong></div>
    <div><span>Synthetic updates · tie</span><strong>{score(trial['agent'])} <small>vs</small> {score(trial['wse'])}</strong></div>
  </div>
  <div class="pair">
    <div>
      <h3>Where the marks differed</h3>
      <p>Both unaided replies urged faster filter delivery. Neither checked whether delivery, safe trials or interim
      supply were feasible. One also left readers to infer why a general risk filing could not clear a specific tool.</p>
      <p>The assisted replies made these checks explicit. The UMC advice tied. A good checklist could have prompted the same questions.</p>
    </div>
    <div>
      <table class="marks">
        <caption>Advice scores · five points per case</caption>
        <thead><tr><th scope="col">Reply</th><th scope="col">A</th><th scope="col">B</th>
        <th scope="col">C</th><th scope="col">Total</th></tr></thead>
        <tbody>{''.join(rows)}</tbody>
      </table>
    </div>
  </div>
  <div class="pair method">
    <div>
      <h3>How the advice was scored</h3>
      <p>Two fresh agent conversations per group received the same anonymized packet. Only one group saw WSE’s
      proposed checks. A separate machine reviewer graded unlabeled replies on commitment, reasoning, evidence,
      action and limits. No retries.</p>
      <p class="links">{anchor(FILES + '/experiment/packet.txt', 'Packet')} {anchor(FILES + '/experiment/supplement.txt', 'WSE advice')}
      {anchor(FILES + '/experiment/replies.md', 'Replies')} {anchor(FILES + '/rubric.json', 'Rubric')} {anchor(FILES + '/experiment/marks.json', 'Marks')}</p>
    </div>
    <div>
      <h3>How the update test differed</h3>
      <p>One unaided agent and WSE each assessed six fictional tools. Both matched every status at two dates and
      every set of changed checks. The test designer worked independently. The WSE adapter author saw the answer key.</p>
      <p class="links">{anchor(FILES + '/revision/packet.txt', 'Synthetic packet')} {anchor(FILES + '/revision/key.json', 'Key')}
      {anchor(FILES + '/results.json', 'Full results')}</p>
    </div>
  </div>
  <aside>
    <h3>What remains unproven</h3>
    <p>The designers chose cases with known adverse outcomes. Models may have recognized them. Every public case
    lacked evidence to proceed, so this test cannot tell us how often sound proposals would be delayed.</p>
    <p><strong>Before funding a rollout,</strong> compare both approaches on new, authorized decisions with qualified
    reviewers. Include proposals that should pass. Track changed actions, unjustified holds, staff time and delay costs.</p>
  </aside>
</section>"""


STYLE = """
:root{
  --ink:#183b34;--pine:#123f39;--teal:#006658;--muted:#50645e;--rule:#c9d6ce;
  --page:#f6f6f0;--paper:#fffefa;--mint:#e6f2eb;--rust:#963919;--sand:#fcf0df;
  --serif:Georgia,"Times New Roman",serif;--mono:ui-monospace,Consolas,"Liberation Mono",monospace;
  color:var(--ink);background:var(--page);font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif;
  font-variant-numeric:tabular-nums;-webkit-text-size-adjust:100%;
}
*{box-sizing:border-box;min-width:0}
body,fieldset,h1,h2,h3,p,dl,dd{margin:0}
body{overflow-wrap:anywhere}
main,header,footer{width:min(1110px,91%);margin:auto}
a{color:var(--teal);text-underline-offset:3px;text-decoration-thickness:1px}
a:hover{text-decoration-thickness:2px}
:focus-visible,label:has(:focus-visible){outline:3px solid #c8531c;outline-offset:4px}
.sr,.skip:not(:focus){position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
.skip:focus{display:inline-block;margin:10px}
header,nav,.brand,.switch,footer{display:flex;align-items:center;justify-content:space-between;gap:1rem}
header{padding:1.05rem 0;font-size:.94rem}
.brand{justify-content:start;font-weight:700;font-size:1.04rem;letter-spacing:-.03em;gap:.65rem}
.brand svg{width:2.15rem;flex:none;display:block}
nav{gap:1.7rem}
nav a{font-weight:600;text-decoration:none;padding:.5rem 0}
nav a:hover{text-decoration:underline}
h1,h2,.amount,.scores strong{font:400 clamp(2rem,3.3vw,2.7rem)/1.08 var(--serif);letter-spacing:-.035em;text-wrap:balance}
h1{font-size:clamp(2.6rem,4.3vw,3.68rem)}
h3,caption{font-weight:700;font-size:1.08rem;letter-spacing:-.015em;margin-bottom:.55rem;text-align:left}
p{text-wrap:pretty}
p+p{margin-top:.75rem}
.small,.date,footer{font-size:.91rem;color:var(--muted)}
.eyebrow{font:600 .765rem/1.4 var(--mono);text-transform:uppercase;letter-spacing:.075em;color:var(--teal);margin-bottom:.75rem}
.hero,.before,.after,.pair{display:grid;grid-template-columns:1fr 1fr;gap:5%}
.hero{color:var(--paper);background:var(--pine);padding:clamp(1.5rem,3vw,2.6rem);align-items:center;border-radius:12px}
.hero .eyebrow{color:#baebd4}
.hero .finding{border-left:1px solid #72928a;padding-left:10%;font-size:1.12rem}
.finding strong{color:#ffdab0;font-weight:600}
section{margin-top:3rem;border-top:1px solid #95a9a0;padding-top:1.8rem;scroll-margin-top:1rem}
#cases{margin-top:1.75rem;padding:0;border:0}
fieldset{padding:0;border:0;display:grid;gap:.55rem}
label,summary{cursor:pointer;font-weight:600}
.case{grid-template-columns:repeat(3,1fr);margin:1rem 0 .8rem}
label{display:flex;align-items:center;justify-content:center;gap:.65rem;border:1px solid #abbeb4;
  min-height:46px;border-radius:7px;background:var(--paper);padding:.6rem}
.case label{justify-content:start;font-size:1.04rem;padding:.85rem 1.15rem}
label span{color:var(--muted);font-weight:400;font-size:.92rem}
label:hover,label:has(:checked){background:var(--mint);border-color:var(--teal)}
label:has(:checked){box-shadow:inset 0 0 0 1px var(--teal)}
input{width:1rem;height:1rem;accent-color:var(--teal);margin:0;cursor:pointer;flex:none}
article{background:var(--paper);border:1px solid var(--rule);border-radius:10px;margin-bottom:.85rem}
.before,.after{padding:clamp(1.3rem,2.5vw,2rem);gap:4%}
.before h2{font-size:clamp(1.94rem,3.1vw,2.55rem)}
.date{margin:.6rem 0 1rem}
.links{display:flex;gap:.35rem 1rem;flex-wrap:wrap;font-size:.87rem;margin-top:1rem}
.advice{border-left:1px solid var(--rule);padding-left:8%}
.advice .eyebrow,.after .eyebrow{color:var(--rust)}
.call{font-size:1.07rem;line-height:1.4;font-weight:600}
dl{margin-top:1rem}
dl div{border-top:1px solid var(--rule);padding-top:.65rem;display:grid;grid-template-columns:30% 1fr;gap:4%;font-size:.91rem}
dl div+div{margin-top:.65rem}
dt{font-weight:600}
summary{list-style:none;display:flex;justify-content:space-between;align-items:center;
  padding:.7rem clamp(1.3rem,3vw,2.3rem);background:var(--pine);color:white;border-radius:0 0 9px 9px}
summary::-webkit-details-marker{display:none}
summary:hover{background:var(--teal)}
summary::after{content:"+";font:1.5rem var(--mono)}
details[open] summary::after{content:"−"}
.close,details[open] .reveal{display:none}
details[open] .close{display:block}
details[open] summary{border-radius:0}
.after{background:var(--sand);border-radius:0 0 9px 9px;color:#512818}
.after .amount{font-size:clamp(1.7rem,3vw,2.24rem);margin-top:0}
.after a{color:#783218}
.deck{font-size:1.09rem;color:var(--muted);max-width:74ch;margin-top:.85rem}
.switch{margin:1.7rem 0 1.1rem}
.step{grid-template-columns:repeat(4,1fr);gap:.4rem}
.step label{font-size:.94rem;padding:.6rem .85rem;gap:.4rem}
table{width:100%;border-collapse:collapse;background:var(--paper);text-align:right;font-size:.94rem}
th,td{padding:.88rem .8rem;border-bottom:1px solid var(--rule)}
th:first-child{text-align:left}
thead th{background:#e1eae1;font-size:.86rem}
thead .step-view{background:var(--pine);color:white}
td.step-view{background:var(--mint);font-size:1.02rem}
.loss{color:var(--rust)}
.gain{color:var(--teal)}
.lesson{border-left:3px solid var(--rust);padding:.2rem 1rem;margin-top:1.35rem}
.scores{display:grid;grid-template-columns:1fr 1fr 1.3fr;gap:1rem;padding:1.5rem 2rem;
  background:var(--pine);color:white;margin:1.7rem 0;border-radius:9px}
.scores div+div{padding-left:10%;border-left:1px solid #78938e}
.scores span{color:#c6efd9}
.scores strong{display:block;margin-top:.4rem}
.scores small{font:1.05rem var(--serif);letter-spacing:0}
.pair{align-items:start}
.marks th,.marks td{padding:.45rem .65rem}
.method{margin:2rem 0;padding-top:1.5rem;border-top:1px solid var(--rule)}
aside{padding:1.7rem 2rem;background:var(--mint);border-radius:8px}
footer{border-top:1px solid var(--rule);margin-top:2rem;padding:1.4rem 0 2rem;flex-wrap:wrap}
@media screen and (max-width:900px){
  .case label{font-size:.98rem;gap:.4rem;padding:.7rem}
  .case label span{font-size:.84rem}
  .switch{display:block}
  .step{margin-top:.6rem}
  .money td,.money th{font-size:.86rem;padding:.65rem .4rem}
  dl div{display:block}
  .scores{padding:1.2rem}
}
@media screen and (max-width:760px){
  .hero,.before,.after,.pair{grid-template-columns:1fr;gap:1.25rem}
  .advice,.hero .finding{border:none;padding:1rem 0 0;border-top:1px solid var(--rule)}
  .hero .finding{font-size:1rem;border-color:#6e8d86}
  .case label{flex-direction:column;gap:0;line-height:1.4}
  .case label input{margin-bottom:.35rem}
  .brand{font-size:.95rem}
  header{padding:.85rem 0;display:block}
  nav{gap:.8rem;font-size:.9rem;margin-top:.35rem}
  .money,.money tbody,.money tr,.money td,.money th{display:block}
  .money thead{display:none}
  .money tr{margin-bottom:1rem}
  .money th,.money td{padding:.55rem .8rem;font-size:.93rem}
  .money th{background:#e1eae1}
  .money td{display:flex;justify-content:space-between;gap:1em}
  .money td::before{content:attr(data-label);text-align:left;color:var(--muted)}
  .money .step-view::before{content:"Net at " attr(data-label);font-weight:bold;color:var(--ink)}
  .scores{grid-template-columns:1fr 1fr}
  .scores div:last-child{grid-column:1/-1;padding:1rem 0 0;border:0;border-top:1px solid #78938e}
  .step label{padding:.4rem .15rem;gap:.25rem;font-size:.84rem}
  .step input{width:.875rem;height:.875rem}
  .deck{font-size:1rem}
  aside{padding:1.25rem}
}
@media screen and (max-width:490px){
  main,header,footer{width:92%}
  h1{font-size:2.18rem}
  .hero,.before,.after{padding:1.15rem}
  .hero{gap:1rem}
  .case{gap:.35rem}
  .case label{padding:.6rem .15rem}
  .case label span{font-size:.78rem}
  .eyebrow{font-size:.71rem}
  section{margin-top:2rem;padding-top:1.4rem}
  .scores span{font-size:.89rem}
  .marks th,.marks td{padding:.55rem .4rem;font-size:.86rem}
  .links{row-gap:.6rem}
}
@media screen and (max-width:370px){
  .step{grid-template-columns:1fr 1fr}
  .case label{font-size:.86rem;text-align:center}
}
@media print{
  @page{size:A4;margin:12mm 13mm}
  :root{font-size:10pt;line-height:1.37;background:white;-webkit-print-color-adjust:exact;print-color-adjust:exact}
  main,header,footer{width:100%}
  fieldset,nav,summary,.switch,.skip{display:none}
  header{padding:0 0 .6rem}
  .hero{padding:1.2rem 1.45rem;gap:3%}
  h1{font-size:23pt}
  .hero .finding{font-size:10pt;padding-left:6%}
  .before h2,h2{font-size:18.5pt}
  .after .amount{font-size:17pt}
  #cases{margin-top:.8rem}
  #cases>p{font-size:9pt;margin-block:.4rem}
  .case-view{break-inside:avoid;margin-bottom:.8rem}
  #case-A,#case-B{line-height:1.28;font-size:9.5pt}
  #case-A :is(.before,.after),#case-B :is(.before,.after){padding:.7rem 1rem}
  .before,.after{padding:1rem 1.1rem;gap:3%}
  .advice{padding-left:5%}
  .call{font-size:10pt}
  .date,.links,.eyebrow{margin-block:.4rem}
  .links{font-size:8.5pt;gap:.3rem .6rem}
  dl{margin-top:.6rem}
  dl div{display:block;font-size:9pt;padding-top:.36rem}
  dt,dd{display:inline}
  dt{margin-right:.35rem}
  dl div+div{margin-top:.35rem}
  details::details-content{display:block;content-visibility:visible}
  .small{font-size:9pt}
  #case-C,#comparison{break-before:page}
  #comparison{margin:0}
  .money thead th,.money tbody td,.money tbody th{font-size:8.15pt;padding:.67rem .19rem;line-height:1.35}
  .money thead th{vertical-align:bottom}
  .money th:first-child{width:13%}
  .money th:nth-child(4){width:13%}
  .money{margin-top:1.45rem}
  .pair{gap:4%}
  .marks td,.marks th{padding:.48rem}
  footer{margin-top:1.4rem}
}
"""


def visibility():
    # Native radio selection works offline without scripts. Older browsers show all rows.
    rules = []
    for key in CASES:
        rules.append(f'#cases:has(input[value="{key}"]:checked) article:not(#case-{key})')
    for index, key in enumerate(STEPS):
        rules.append(f'#cost:has(input[value="{key}"]:checked) .step-view:not(:nth-last-child({len(STEPS) - index}))')
    return "@media screen{\n" + ",\n".join(rules) + "{display:none}\n}"


def render():
    data = read(HERE / "results.json")
    for filename, receipt in data["sha256"].items():
        if sha256((ROOT / filename).read_bytes()).hexdigest() != receipt:
            raise ValueError(f"Experiment inputs changed. Recheck {filename} before publishing.")
    designs = read(HERE / "experiment/design.json")["cases"]
    policies = {p["id"]: p for p in read(ROOT / "cases/decision/policy.json")["profiles"]}
    sources = {s["id"]: s for s in read(HERE / "acceptance-sources.json")["sources"]}
    sources.update(read(ROOT / "research/replay/mailiao/sources.json")["sources"])
    rights = read(ROOT / "research/board/incidents/rights.json")[0]
    sources.update({f"rights-umc:{i}": item for i, item in enumerate(rights["sources"])})
    history = data["historical"]
    articles = "".join(
        scenario(k, history[k], designs[k], policies[designs[k]["profile"]], sources) for k in CASES
    )
    labels = {k: f'{info["topic"]} <span>{info["name"]}</span>' for k, info in CASES.items()}
    mark = (ROOT / "apps/scope/ui/mark.svg").read_text(encoding="utf-8")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>Before we commit · World Standards Engine</title>
<style>{STYLE}{visibility()}</style>
</head>
<body>
<a class="skip" href="#cases">Skip to cases</a>
<header>
  <div class="brand"><span aria-hidden="true">{mark}</span>World Standards Engine</div>
  <nav aria-label="Report"><a href="#cases">Cases</a><a href="#cost">Break-even</a>
    <a href="#comparison">Model comparison</a></nav>
</header>
<main>
  <div class="hero">
    <div><p class="eyebrow">Executive brief &nbsp; / &nbsp; Taiwan</p>
      <h1>Would earlier checks change the decision?</h1></div>
    <p class="finding">WSE flagged missing evidence in all three cases. The unaided models reached the same
    decisions. <strong>No savings were established.</strong></p>
  </div>
  <section id="cases" aria-label="Reconstructed decisions">
    <p class="eyebrow">01 &nbsp; / &nbsp; Reconstructed decisions</p>
    <p>These hypothetical decisions use public records. Missing evidence alone cannot show that a company skipped a check.</p>
    {choices("case", "Choose a case", labels)}
    {articles}
  </section>
  {economics(history)}
  {comparison(data, read(HERE / "experiment/marks.json"))}
</main>
<footer>
  <span>Offline report · Saved results only · Practitioner review pending</span>
  {anchor(STUDY, "Research and reproduction files on GitHub")}
</footer>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if the saved report is missing or stale")
    args = parser.parse_args()
    page = ("\n".join(line.rstrip() for line in render().splitlines()) + "\n").encode("utf-8")
    if args.check:
        if not REPORT.is_file() or REPORT.read_bytes() != page:
            parser.error("Missing or stale report. Run python -m research.decision.brief")
    else:
        REPORT.parent.mkdir(parents=True, exist_ok=True)
        REPORT.write_bytes(page)
    print(f"{'Verified' if args.check else 'Wrote'} {REPORT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
