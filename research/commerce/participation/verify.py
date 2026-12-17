"""Offline register + timing and burden checks. Optional local source replay."""
import argparse
from datetime import date, datetime
from fractions import Fraction
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

from extract import body, digest, pages

HERE = Path(__file__).resolve().parent
REGISTER = '392a4c0b4ba98620009e3ac98068005c21143ddd054ad77df4adb44554f63db8'
DAY = date(2026, 12, 17)


def require(condition, msg):
    if not condition:
        raise ValueError(msg)


def load():
    data = (HERE / 'sources.json').read_bytes()
    require(digest(data) == REGISTER, 'source register digest changed')
    reg = json.loads(data)
    require(reg['edition'] == 'participation/1' and date.fromisoformat(reg['cutoff']) == DAY, 'edition')
    keys, urls = set(), set()
    for row in reg['sources']:
        k = row['id']
        require(re.fullmatch('[a-z0-9][-a-z0-9.]*', k) and k not in keys, 'ID')
        keys.add(k)
        u = urlsplit(row['url'])
        require(u.scheme == 'https' and u.hostname and not u.username and row['url'] not in urls, k)
        urls.add(row['url'])
        seen = datetime.fromisoformat(row['observed'].replace('Z', '+00:00'))
        require(seen.tzinfo and date.fromisoformat(row['recordDay']) <= seen.date() <= DAY, 'clock '+k)
        require(row['size'] > 0 and row['pins'] and row['origin'] and row['hints'], 'blank '+k)
        require(re.fullmatch('[0-9a-f]{64}', row['sha256']), k)
        for p in row['pins']:
            n = p['page'] - 1
            require(0 <= n < len(row['pageChars']), 'page '+k)
            require(0 <= p['begin'] < p['end'] <= row['pageChars'][n], 'range '+k)
            require(re.fullmatch('[0-9a-f]{64}', p['sha256']) and p['locator'] and p['about'], 'pin '+k)
    for row in reg['gaps']:
        require(row['url'] not in urls and row['limit'] and 'sha256' not in row, 'negative')
    return reg, {r['id']:r for r in reg['sources']}


def notice(rule, elapsed):
    """Hypothetical time-only screen, conditional on all delivery premises."""
    if rule is None:
        return 'withheld'
    return 'reached' if elapsed >= rule else 'later'


def notices(reg, rows):
    out = {}
    for a in reg['agreements']:
        src = a['source']
        signed = date.fromisoformat(a['agreementDay'])
        filed = date.fromisoformat(a['filed'])
        require(signed < filed <= DAY, 'filing clock')
        require(rows[src]['recordDay'] == rows[a['daySource']]['recordDay'] == a['filed'], 'filing link')
        require(a['accession'].replace('-', '') in rows[src]['url'], 'accession link')
        require(a['index'] in rows, 'EDGAR metadata dependency')
        require(a['priority'][0] == 'order', 'order priority')
        account, provider = a['noticeHours'][:2]
        out[src] = {'toCustomer':notice(account, 48), 'toCoreWeave':notice(provider, 48),
                    'usableReply':'unestablished'}
    require([out[k]['toCoreWeave'] for k in ['cwms','cwnv','cwme','cwoa']] ==
            ['reached','withheld','later','reached'], '48h to provider')
    require([out[k]['toCustomer'] for k in ['cwms','cwnv','cwme','cwoa']] ==
            ['reached','withheld','reached','reached'], '48h to customer')
    require(notice(24, 23) == 'later' and notice(24, 24) == 'reached'
            and notice(72, 71) == 'later' and notice(72, 72) == 'reached'
            and notice(None, 720) == 'withheld', 'deeming boundary')
    return out


def block_clock():
    """Worked example only. Assumes a running consumer, no extension or early exit."""
    expiry = 11 * 60 + 30
    warning = expiry - 40
    begin = expiry - 30
    unshare = 10 * 60 + 55  # Hypothetical action, before the cutoff.
    require(warning < unshare < begin and warning + 10 == begin, 'warning and cutoff')
    require(begin - unshare == 5 and begin == 11 * 60, 'five minutes to termination start')
    marks = {'warning': warning, 'unshareAssumed': unshare,
             'terminationBegins': begin, 'expiry': expiry}
    return {k: f'{minute // 60:02d}:{minute % 60:02d}' for k, minute in marks.items()}


def burdens(agency):
    # Independent multiplication at printed precision. Do not infer their intended corrections.
    v = agency['provider']
    literal = Fraction(v['printedHours'])
    implied, per = [], []
    for i, n in enumerate(v['newAccounts']):
        h = Fraction(v['annualHours'][i], n)
        implied.append(str(h))
        require(h != literal and abs(h-literal) < Fraction(1,20), 'one-place compatibility')
        cost = h * v['hourlyUSD']
        require(abs(cost-v['perAccountUSD']) < Fraction(1,2), 'nearest dollar compatibility')
        require(cost*n == v['perFirmUSD'][i], 'per entity')
        require(cost*n*v['entities'][i] == v['totalUSD'][i], 'provider estimate')
        per.append(int(cost * n))
    require(implied == ['33/100'] * 2 and per == [3894,38940], 'rows reconstructed')
    r = agency['review']
    cost = r['notifications'] * r['staff'] * Fraction(r['hourlyUSD']) * r['hoursEach']
    require(cost == 1023000 and cost-r['publishedUSD'] == 613800, 'government review cost')
    gaps = {}
    for k in ('initial','update','reseller'):
        n,h,total=agency['publicHours'][k]
        gaps[k] = n*h-total
    require(gaps == {'initial':549, 'update':45, 'reseller':0}, 'public burden multiplication')
    return {'providerLiteralCents':int(literal*v['hourlyUSD']*100),
            'providerHoursImplied':implied, 'providerAnnualUSD':per,
            'reviewAsPrintedUSD':r['publishedUSD'], 'reviewProductUSD':int(cost),
            'reviewDifferenceUSD':int(cost-r['publishedUSD']), 'hourProductsLessPrinted':gaps}


def agenda(reg):
    earlier, later = reg['agency']['agenda']
    require(earlier[2:] == ['Final Action','12/00/2026'] and later[2:] == ['Withdrawn','12/16/2025'],
            'do not convert a projected month to a date')
    return {'plannedMonth':earlier[3], 'reportedWithdrawal':later[3]}


def check_downstream(path, reg, rows):
    # Optional cross-study match. Never calls another evaluator.
    payload = json.loads(Path(path).read_bytes())
    index = {s['id']:s for s in payload['sourceRecords']}
    for a in reg['agreements']:
        old = index[a['priorSource']]
        new = rows[a['source']]
        require((old['sha256'],old['url']) == (new['sha256'],new['url']), 'exhibit differs')
        require(old['filing']['accession'] == a['accession'] and old['known'] == a['filed'], 'index differs')


def select_raw(folder, rows, keys):
    raw, text = {}, {}
    for k in keys:
        r = rows[k]
        data = body(folder,k)
        require(len(data) == r['size'] and digest(data) == r['sha256'], 'body differs '+k)
        pp = pages(data,r['kind'])
        require([len(p) for p in pp] == r['pageChars'], 'text version differs '+k)
        for i,p in enumerate(r['pins']):
            excerpt = pp[p['page']-1][p['begin']:p['end']]
            require(digest(excerpt) == p['sha256'] and excerpt.startswith(p['anchor']), f'{k} pin {i+1}')
        text[k], raw[k] = pp, data
    return text,raw


def check_edgar(reg, text, raw):
    definitions = set()
    for a in reg['agreements']:
        k = a['source']
        idx = json.loads(raw[a['index']])
        if 'filings' in idx:
            idx = idx['filings']['recent']
        require(idx['accessionNumber'].count(a['accession']) == 1, 'accession ambiguity')
        j = idx['accessionNumber'].index(a['accession'])
        require((idx['filingDate'][j],idx['acceptanceDateTime'][j]) ==
                (a['filed'],a['acceptedUTC']), 'SEC row')
        s = text[k][0]
        require(s.count('/s/') == 2, 'signature indicators '+k)
        m = re.search('Reserved Instances ?” means (the exclusive use [^.]+)\\.',s)
        require(m and 'Reserved Instance Order Form' in m.group(1), 'definition '+k)
        definitions.add(m.group(1))
        part = s.split('order of precedence shall be:')[1].split('Titles and headings')[0]
        markers = {'order':'applicable Order Form','attachments':'any exhibit',
                   'text':'body of this Agreement','documentation':'the Documentation'}
        require(sorted(markers, key=lambda name:part.index(markers[name])) == a['priority'], 'priority '+k)
        clock = re.findall(r'deemed received (\d+ hours|\[\*\]) after',s)
        hours = [None if x == '[*]' else int(x.split()[0]) for x in clock]
        require(hours == a['noticeHours'], 'clock '+k)
    require(len(definitions) == 1, 'reservation definitions diverge')
    ms, oa = text['cwms'][0], text['cwoa'][0]
    require('during the Termination Period, CoreWeave may' in ms, 'transfer window')
    require('following the expiration of the Termination Period, CoreWeave may' in oa, 'transfer window')
    require('Section 10(f) below' in oa and 'e. Transition Services' in oa and 'f. Survival' in oa, 'cross-reference')


def check_cost_source(reg, text, raw):
    a = reg['agency']
    p = text['iaasfr.pdf']
    require('20 1,837 100 1,000' in p[15] and '0.3 0.3' in p[15] and
            '33 330 118 118 39 39' in p[15] and '3,894 38,940' in p[15]
            and '77,880 71,532,780' in p[15], 'table 3 text layer')
    # This reading of the grid is also checked separately on the visible PDF.
    for k in ('initial','update','reseller'):
        n,h,total=a['publicHours'][k]
        require(f'{n} respondents * {h} hours' in p[27] and f'{total:,} hours' in p[27], 'PRA hours')
    for same in (p[27],text['nprm-xml'][0]):
        m = re.search(r'Government is \$([\d,]+) \((\d+) notifications \* (\d+) staff @GS[–-]12 salary '
                      r'\(\$([\d.]+)/hr\) \* average of (\d+) hours each', same)
        require(m and m.groups()==('409,200','500','2','102.30','10'), 'review line')
    meta = json.loads(raw['nprm-head'])
    require(meta['publication_date']=='2024-01-29' and not meta['corrections']
            and meta['regulation_id_numbers']==['0694-AJ35'], 'proposal metadata')
    for tag, key, (pub,label,action,d) in zip(('ag-xml-old','ag-xml'),('iaasreg','iaasreg2'),a['agenda']):
        agenda_doc = ET.fromstring(raw[tag])
        require(agenda_doc.findtext('.//PUBLICATION_ID') == pub, 'publication')
        records = [(x.findtext('TTBL_ACTION'),x.findtext('TTBL_DATE')) for x in agenda_doc.iter('TIMETABLE')]
        require(records[-1] == (action,d) and 'Publication ID: '+label in text[key][0]
                and action+' '+d in text[key][0], 'timetable')
    require(text['iaas-ecfr7'][0]=='PART 7 [RESERVED]' and '§ 791.302 Prohibited VCS hardware transactions' in
            text['iaas-ecfr'][0], 'part crosscheck')


def check_history(reg,text,rows):
    src = text['aws-history'][0]
    for (stamp,title),p in zip(reg['awsLog'],rows['aws-history']['pins'],strict=True):
        day=date.fromisoformat(stamp)
        month={2:'February',7:'July',10:'October'}[day.month]
        visible=f"{month} {day.day}, {day.year}"
        section = src[p['begin']:p['end']]
        require(section.startswith(title) and section.endswith(visible),'history '+stamp)
    require('continue to run in the reserved capacity' in text['aws-end'][0]
            and 'continue to run normally outside' in text['aws-cancel'][0], 'coverage distinction')
    guide, share = text['aws-block'][0], text['aws-block-share'][0]
    require('Capacity Blocks end at 11:30AM Coordinated Universal Time (UTC)' in guide
            and 'begins at 11:00AM Coordinated Universal Time (UTC)' in guide, 'block terms')
    for marker in ('first-come, first-served', 'EventBridge event 40 minutes before',
                   'begin to terminate in 10 minutes', 'at any time until 30 minutes before',
                   'Any running instances continue running until 30 minutes before'):
        require(marker in share, 'shared block ' + marker)
    terms = text['aws-st'][0]
    require('Service Terms will control over this document' in text['aws-csa'][0]
            and '30 minutes (for instance types) or 60 minutes (for UltraServer type)' in terms
            and 'may terminate your instances without notice' in terms
            and 'Capacity Blocks are nontransferable' in terms
            and 'Only the owner account can extend a shared Capacity Block' in share, 'terms and guide')
    require('seven days to accept' in text['aws-ram-invite'][0] and
            'within 12 hours' in text['aws-billa'][0], 'different AWS clocks')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw',type=Path,help='private directory of authorized bodies named by source ID')
    parser.add_argument('--only',nargs='+',help='check only these source bodies. No cross-body assertions.')
    parser.add_argument('--downstream',type=Path,help='optional nv-downstream/sources.json for overlap check')
    args=parser.parse_args()
    reg,rows=load()
    out={'receiptRows':len(rows),'pins':sum(len(r['pins']) for r in rows.values()),'excluded':len(reg['gaps']),
         'blockExampleUTC':block_clock(),'notices48h':notices(reg,rows),'agency':burdens(reg['agency']),'agenda':agenda(reg),
         'raw':'not checked','prior':'not checked'}
    if args.downstream:
        check_downstream(args.downstream,reg,rows)
        out['prior']='4 matching exhibits'
    if args.only:
        require(args.raw and set(args.only) <= set(rows) and len(args.only)==len(set(args.only)), 'source selection')
    if args.raw:
        text,raw=select_raw(args.raw,rows,args.only or rows)
        if args.only:
            out['raw']={'subset':args.only}
        else:
            check_edgar(reg,text,raw)
            check_cost_source(reg,text,raw)
            check_history(reg,text,rows)
            out['raw']='all bodies and ranges, selected text and numeric checks'
    print(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True))


if __name__=='__main__':
    main()
