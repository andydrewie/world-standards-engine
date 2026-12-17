import assert from 'node:assert/strict'
import {createInterface} from 'node:readline'
import {hash, parse, canonical} from './wire.mjs'
import {inspect} from './inspect.mjs'

const lines = createInterface({input: process.stdin})[Symbol.asyncIterator]()
async function generated() {
  const bytes = Buffer.from((await lines.next()).value)
  assert.equal(canonical(parse(bytes)) === bytes.toString(), true, 'CLI emitted noncanonical bytes')
  return bytes
}

const receipts = [], versions = new Set(), counts = {}
let failed = 0
for await (const line of lines) {
  const [id, prior] = line.split(' ')
  const request = await generated()
  const previous = prior === 'none' ? undefined : await generated()
  const bytes = await generated()
  try {
    const r = inspect(bytes, {request, previous})
    assert.ok(r.current.requestMatched && (!previous || r.previous.requestMatched))
    versions.add(r.current.implementationSha256)
    if (previous) versions.add(r.previous.implementationSha256)
    counts[r.handoff] = (counts[r.handoff] ?? 0) + 1
    receipts.push([id, prior, r.sourceDigest])
  } catch (error) {
    console.error(id, error.message)
    failed++
  }
}
assert.ok(receipts.length && !failed)
assert.equal(versions.size, 1, 'Producer changed during replay. Re-run on a single source tree.')
console.log(JSON.stringify({
  implementationSha256: [...versions][0], count: receipts.length,
  comparisons: receipts.filter(([, p]) => p !== 'none').length, handoffs: counts, catalogSha256: hash(receipts)
}, null, 2))
