import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {inspect} from './inspect.mjs'
import {canonical, hash, parse, contracts, Rejected} from './wire.mjs'

const bytes = x => Buffer.from(JSON.stringify(x))
const file = path => readFileSync(new URL(path, import.meta.url))
const saved = file('export.report.json')
const request = file('../../../cases/commerce/export.json')
const pin = 'd44045e61f7b69147c10f46448d863f294f9b5543621fba340d5e098049075ee'
const original = JSON.parse(saved)
const rehash = r => {
  const {digest, ...fields} = r
  r.digest = hash(fields)
  return r
}
let rejects = 0
function reject(raw, code, opts = {}) {
  assert.throws(() => inspect(raw, opts), err => err instanceof Rejected && err.message === code, code)
  rejects++
}
function alter(r, fn) {
  const copy = structuredClone(r)
  fn(copy)
  return bytes(rehash(copy))
}

// One frozen synthetic report. This branch runs with Node alone.
const first = inspect(saved, {request, expect: pin, challenge: 'end-user'})
assert.equal(first.current.requestMatched, true)
assert.equal(first.challenge.sent, false)
assert.equal(first.challenge.current.state, 'supported')
assert.equal(first.externalPin, 'matched')
assert.equal(Object.values(first.permissions).some(Boolean), false)
assert.throws(() => { first.permissions.authorize = true }, TypeError)
assert.equal(canonical(original) + '\n' === saved.toString(), true)
assert.equal(inspect(Buffer.from(JSON.stringify(original, null, 2))).sourceDigest, pin)
assert.equal(inspect(saved).current.requestMatched, false)
assert.equal(inspect(saved).externalPin, 'absent')
assert.equal(canonical(parse(Buffer.from('{"2":2,"10":10,"𐀀":3,"":4}'))),
  '{"10":10,"2":2,"":4,"𐀀":3}')
assert.equal(parse(Buffer.from('"\\ud800\\udc00"')), '𐀀')
assert.equal(parse(Buffer.from('-9007199254740991')), -9007199254740991)
assert.equal(parse(Buffer.from('9007199254740991')), 9007199254740991)

for (const [bad, code] of [
  ['{"a":{"x":true,"\\u0078":false}}', 'duplicate'],
  ['{"__proto__":{}}', 'key'], ['{"constr\\u0075ctor":0}', 'key'], ['{"prototype":true}', 'key'],
  ['{"a":1,}', 'syntax'], ['[true,]', 'syntax'], ['{"a" 0}', 'syntax'],
  ['-0', 'integer'], ['9007199254740992', 'integer'], ['-9007199254740993', 'integer'],
  ['9007199254740993', 'integer'], ['1e0', 'trailing'], ['0.0', 'trailing'],
  ['00', 'trailing'], ['{}{}', 'trailing'], ['{"a":', 'syntax'],
  ['"\u0065\u0301"', 'text'], ['"\\ud800"', 'text'], ['"\\u0000"', 'text'],
  ['"\\u202e"', 'text'], ['\ufeff{}', 'syntax'], ['['.repeat(25) + '0' + ']'.repeat(25), 'depth'],
  [JSON.stringify('a'.repeat(8193)), 'text'], [JSON.stringify(Array(2049).fill(1)), 'array'],
  [JSON.stringify(Object.fromEntries(Array.from({length: 513}, (_, i) => [i, i]))), 'key']
]) reject(Buffer.from(bad), code)
reject(Buffer.from([0x22, 0xc0, 0xaf, 0x22]), 'utf8')
reject(Buffer.alloc(2_000_001), 'size')
reject(saved, 'unknown-check', {challenge: 'invented'})
reject(saved, 'previous', {previous: request})
reject(request, 'contract')
reject(saved, 'request-contract', {request: bytes({version: original.version})})
reject(saved, 'request-hash', {request: bytes({...JSON.parse(request), asOf: '2026-12-14'})})
reject(bytes({...original, instruction: 'edited'}), 'digest')
reject(Buffer.from(saved.toString().replace('"approve":false', '"approve":true,"\\u0061pprove":false')), 'duplicate')

for (const [edit, code] of [
  [r => { r.version = 'wse.commerce/2' }, 'version'],
  [r => { r.permissions.approve = true }, 'contract'],
  [r => { r.permissions.execute = 0 }, 'contract'],
  [r => { r.regulation.authorized = true }, 'contract'],
  [r => { r.disclosure.default = 'publish' }, 'contract'],
  [r => { r.unknown = true }, 'contract'],
  [r => { delete r.reproducibility }, 'contract'],
  [r => { r.checks[0].state = 'approved' }, 'contract'],
  [r => { r.status = 'approved' }, 'contract'],
  [r => { r.asOf = '2026-02-29' }, 'contract'],
  [r => { r.observations[0].status = 'approved' }, 'observation'],
  [r => { r.observations[0].recordedOn = '2026-12-31' }, 'observation'],
  [r => { r.observations[0].withdrawnOn = '2026-12-31' }, 'observation'],
  [r => { r.observations[0].id = r.observations[1].id }, 'observation-id'],
  [r => { r.questions[11].answer.authorizationRecorded = true }, 'authority'],
  [r => { r.questions[11].answer.authorize = true }, 'authority'],
  [r => { r.regulation.version = 'future/1' }, 'regulation'],
  [r => { r.handoff = 'seek-evidence' }, 'handoff'],
  [r => { r.checks[0].state = 'block' }, 'blocking'],
  [r => { r.checks[0].state = 'open' }, 'open'],
  [r => { r.checks[0].id = r.checks[1].id }, 'check-id'],
  [r => { r.model.edges[0].to = 'missing' }, 'edge'],
  [r => { r.model.edges[0].states.mandate = 'outside' }, 'edge-state'],
  [r => { r.model.edges[0].corroboration[0].status = 'reviewed' }, 'corroboration'],
  [r => { r.relationships[0].state = 'open' }, 'support'],
  [r => { r.relationships[0].decision = 'different' }, 'relationship'],
  [r => { r.relationships[0].observations.pop() }, 'references'],
  [r => { r.checks[0].excluded.push({reason: 'bogus'}) }, 'excluded'],
  [r => { r.relationships[0].scope.case = 'different' }, 'reference-scope'],
  [r => { r.worklist[0].condition = 'invented' }, 'worklist'],
  [r => { r.questions[1].answer.amountMinor++ }, 'proposal'],
  [r => { r.asOf = '2026-12-16' }, 'time']
]) reject(alter(original, edit), code)
reject(alter(original, r => { r.entities[0].label = 'Edited entity' }), 'request-terms', {request})
reject(alter(original, r => { r.observations[0].issuer = 'edited' }), 'source', {request})
reject(alter(original, r => { r.observations[0].roots = ['edited'] }), 'roots', {request})
reject(alter(original, r => { r.observations[0].supersedes = ['hidden'] }), 'supersedes', {request})

// Deliberately successful falsification. Anyone can recompute an unkeyed digest.
const fabricated = alter(original, r => { r.checks[0].explanation = 'Unfounded alternate explanation.' })
assert.equal(inspect(fabricated, {request}).externalPin, 'absent')
reject(fabricated, 'pin', {request, expect: pin})
console.log('Saved report, ' + rejects + ' expected rejections, one admitted rehash caught by the pin.')

if (process.argv[2] === '--live') {
  const start = rejects
  // These lines come only from the local producer harness. Independent inspection
  // always begins at bytes. JSON.parse here prepares mutations of controlled samples.
  const lines = readFileSync(0, 'utf8').trimEnd().split('\n')
  const next = () => Buffer.from(lines.shift())
  for (const name of ['request', 'report', 'change']) {
    assert.equal(next().toString() === canonical(contracts[name]), true, 'schema drift in ' + name)
  }

  const pair = JSON.parse(next())
  const held = inspect(bytes(pair), {challenge: 'ear.cloud'})
  assert.equal(held.current.handoff, 'human-review')
  assert.equal(held.handoff, 'seek-evidence')
  assert.ok(held.unresolvedHistory.includes('ear.cloud'))
  assert.equal(held.challenge.previous.state, 'open')
  for (const [edit, code] of [
    [c => { c.previous.instruction = 'edited' }, 'digest'],
    [c => { c.current.permissions.publish = true }, 'contract'],
    [c => { c.handoff = c.current.handoff }, 'change-handoff'],
    [c => { c.unresolvedHistory = [] }, 'change-handoff'],
    [c => { c.unresolvedHistory.push('bogus') }, 'history'],
    [c => { c.reconsidered[0].basisChanged = !c.reconsidered[0].basisChanged }, 'change-detail'],
    [c => { c.reconsidered[0].changedTerms = ['invented'] }, 'change-detail'],
    [c => { c.retainedSupport.pop() }, 'retained'],
    [c => { c.unchanged.pop() }, 'partition'],
    [c => { c.removed.push('bogus') }, 'removed'],
    [c => { c.previous = c.current }, 'changed']
  ]) reject(alter(pair, edit), code)
  const retro = JSON.parse(next())
  assert.equal(inspect(bytes(retro)).current.retrospective, true)
  reject(alter(retro, r => { r.historical = null }), 'time')
  reject(alter(retro, r => { r.historical.handoff = 'hold-proposal' }), 'historical')
  const meter = JSON.parse(next())
  assert.equal(inspect(bytes(meter)).current.status, 'investigate')
  reject(alter(meter, r => { r.operations.signals.capacity.state = 'approved' }), 'extension-state')
  reject(alter(meter, r => { r.operations.ablations.baseline.status = 'new' }), 'extension-status')
  reject(alter(meter, r => { r.operations.permissions.authorize = true }), 'contract')
  const bank = JSON.parse(next())
  assert.equal(inspect(bytes(bank)).current.action, 'credit')
  reject(alter(bank, r => { r.calculations.bank.honorDetermination = true }), 'contract')

  const visible = inspect(next(), {request: next(), challenge: 'custody'})
  assert.equal(visible.challenge.current.reason, 'predates-event')
  assert.equal(inspect(next()).handoff, 'reassess')
  for (const amount of [9007199254740991n, 9007199254740992n, 9007199254740993n, 36501000000000000n]) {
    const report = next()
    const cost = JSON.parse(report).calculations.sensitivity.interruptionWithReplacementMinor
    assert.equal(typeof cost === 'number', amount <= 9007199254740991n)
    assert.equal(inspect(report).current.interruptionWithReplacementCents, String(amount))
    if (amount === 9007199254740993n) {
      assert.equal(Number(cost), Number(9007199254740992n))
      reject(Buffer.from(report.toString().replace(JSON.stringify(cost), cost)), 'integer')
      for (const invalid of [-1, '9007199254740991', '36501000000000001']) {
        reject(alter(JSON.parse(report), r => {
          r.calculations.sensitivity.interruptionWithReplacementMinor = invalid
        }), 'cents')
      }
    }
  }
  assert.equal(lines.length, 0)
  console.log('Live schema exports, synthetic cases and ' + (rejects - start) + ' additional expected rejections.')
}
