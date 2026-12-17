/** Test-only mutations of generated synthetic examples. */
import {readFileSync} from 'node:fs'
const r = JSON.parse(readFileSync(0))
const name = process.argv[2]
if (name === 'provenance') {
  const e = r.evidence
  e[0].withdrawnOn = '2026-11-20'
  e[1].validFrom = '2026-12-22'
  e[2].recordedOn = '2026-12-20'
  e[3].value = null
  e[4].access = 'private'
  e.push({...e[5], id: 'correction', recordedOn: '2026-11-20', supersedes: [e[5].id]})
  e[6].kind = 'forecast'
  e[7].method = 'dummy'
  e[8].reviewer = null
  e[9].kind = 'estimate'
  e[10].scope.extra = {'2': '中', '10': '文', '\u{10000}': 3, '\ue000': 4}
  for (const item of e.filter(x => x.link === 'custody')) {
    item.recordedOn = item.validFrom = '2026-11-10'
  }
} else if (name === 'retrospective') {
  r.asOf = '2026-12-16'
} else {
  const limit = name === 'ceiling'
  Object.assign(r.finance, {restoreDays: limit ? 36500 : 10000, stockDays: 0})
  Object.assign(r.finance.metrics, {
    downtimeDayMinor: limit ? 1000000000000 : 900719925474,
    replaceMinor: limit ? 1000000000000 : Number(name)
  })
}
console.log(JSON.stringify(r))
