/** Independent inspection of an advisory report or a pair, from bytes only. */
import {canonical, contracts, hash, matches, parse, requireThat as check} from './wire.mjs'

const finding = ['supported', 'open', 'block', 'conflict', 'outside']
const provenance = ['current', 'other-scope', 'expired', 'not-effective', 'superseded', 'withdrawn',
  'unresolved', 'unreviewed', 'wrong-method', 'not-fact', 'not-assertion', 'predates-event', 'unresolved-correction']
const closed = Object.freeze({approve: false, authorize: false, execute: false, publish: false})
const same = (a, b) => canonical(a) === canonical(b)
const keys = rows => rows.map(x => x.id)
const unique = xs => new Set(xs).size === xs.length
function sameSet(a, b, label) {
  check(Array.isArray(a) && unique(a) && unique(b) && same([...a].sort(), [...b].sort()), label)
}
function index(rows, label) {
  check(unique(keys(rows)), label)
  return new Map(rows.map(x => [x.id, x]))
}
function integrity({digest, ...fields}) {
  check(digest === hash(fields), 'digest')
}

// Additional controls for extension objects which the exported schemas leave open.
function controls(v) {
  if (v === null || typeof v !== 'object') return
  for (const [k, x] of Object.entries(v)) {
    if (['approve', 'authorize', 'execute', 'publish', 'release', 'authorized', 'executed',
         'authorizationRecorded'].includes(k)) check(x === false, 'authority')
    if (k === 'permissions') check(same(x, closed), 'permissions')
    if (k === 'status') check(finding.includes(x), 'extension-status')
    if (k === 'state') check([...finding, 'available', 'active', 'disputed', 'filed',
      'released', 'subordinated'].includes(x), 'extension-state')
    controls(x)
  }
}

function direction(blocks, gaps, retrospective) {
  if (blocks.length) return ['hold-proposal', 'hold']
  if (gaps.length) return ['seek-evidence', 'investigate']
  return retrospective ? ['reassess', 'reassess'] : ['human-review', 'human-review']
}

function review(r, checks) {
  sameSet(r.blocking, keys(r.checks.filter(x => ['block', 'conflict'].includes(x.state))), 'blocking')
  sameSet(r.open, keys(r.checks.filter(x => x.state === 'open')), 'open')
  check(same([r.handoff, r.status], direction(r.blocking, r.open, r.retrospective)), 'handoff')
  const h = r.historical
  check(r.retrospective === (r.asOf > r.actionDate) && r.retrospective === !!h, 'time')
  if (h) {
    const prior = [...h.open, ...h.blocking]
    check(h.asOf === r.actionDate && unique(prior) && prior.every(id => checks.has(id))
      && h.handoff === direction(h.blocking, h.open, false)[0], 'historical')
  }

  const issues = [...r.blocking, ...r.open]
  const expected = issues.length ? issues : [null]
  sameSet(r.review.map(row => row.condition), expected, 'review')
  // Two distinct tasks can share a downstream condition to recheck.
  sameSet([...new Set(r.worklist.flatMap(row => [row.condition, ...row.alsoRecheck]))], expected, 'worklist')
  for (const row of [...r.review, ...r.worklist]) {
    if (row.condition === null) continue
    const item = checks.get(row.condition)
    check(item && item.owner === row.owner && item.next === row.action, 'review-owner')
  }

  const q = r.questions.map(x => x.answer)
  const {intent, product, quantity, amountMinor, currency, roles} = r.proposal
  check(q[0] === intent && r.institutionalIntent.purpose === intent
    && same(q[1], {product, quantity, amountMinor, currency}) && same(q[2], roles)
    && r.calculations.requestMinor === amountMinor, 'proposal')
  sameSet(q[4], keys(r.relationships), 'representations')
  sameSet(q[5], keys(r.relationships.filter(x => x.state === 'supported')), 'support')
  check(same(q[6], r.checks.map(x => x.rule)), 'requirements')
  sameSet(q[7]?.issues, issues, 'issues')
  check(matches(contracts.request.properties.finance.properties.distress, q[7]?.supplierState), 'supplier')
  check(q[11]?.authorizationRecorded === false && q[11].riskAcceptance === 'external institution',
    'authority')
  sameSet(q[11].reviewers, [...new Set(r.review.map(x => x.owner))], 'reviewers')
  controls(q)
}

function graph(r, checks) {
  const obs = index(r.observations, 'observation-id')
  const nodes = index(r.model.nodes, 'node-id')
  const p = nodes.get('proposal:' + r.proposal.id)
  check(p?.kind === 'proposal' && p.action === r.action && p.revision === r.proposal.revision, 'proposal-node')
  index(r.entities, 'entity-id')
  index(r.model.edges, 'edge-id')
  for (const o of obs.values()) {
    check(provenance.includes(o.status) && o.recordedOn <= r.asOf && checks.has(o.link)
      && (o.withdrawnOn === null || o.withdrawnOn <= r.asOf), 'observation')
  }
  sameSet(keys(r.relationships), keys(r.checks.filter(x => x.method)), 'relationships')
  for (const link of r.relationships) {
    const item = checks.get(link.id)
    check(link.id === link.review && link.state === item.state && link.decision === r.proposal.id
      && link.assertion === item.question, 'relationship')
    sameSet(link.observations, item.refs, 'references')
    const scope = hash(link.scope)
    for (const id of link.observations) {
      const o = obs.get(id)
      check(o?.link === link.id && o.status === 'current' && o.scopeSha256 === scope, 'reference-scope')
    }
    for (const x of item.excluded ?? []) {
      const o = obs.get(x.id)
      check(x.id === undefined ? ['restricted', 'access-ambiguity'].includes(x.reason) : o?.link === link.id && o.status === x.reason
        && o.status !== 'current', 'excluded')
    }
  }
  for (const e of r.model.edges) {
    check(nodes.has(e.from) && nodes.has(e.to) && e.asOf === r.asOf && e.scope.decision === p.id
      && e.scope.action === r.action && e.scope.order === r.proposal.order
      && e.scope.contract === r.proposal.contract, 'edge')
    sameSet(e.checkedBy, Object.keys(e.states), 'edge-checks')
    check(e.checkedBy.every(id => e.states[id] === checks.get(id)?.state), 'edge-state')
    check(e.observations.every(id => obs.has(id)), 'edge-source')
    for (const row of e.corroboration) {
      const o = obs.get(row.id)
      check(o && e.observations.includes(o.id) && Object.keys(row).every(k => row[k] === o[k]), 'corroboration')
    }
    controls(e.facts)
  }
  return obs
}

function linkRequest(bytes, r, observations) {
  if (bytes === undefined) return false
  const q = parse(bytes)
  check(matches(contracts.request, q), 'request-contract')
  check(hash(q) === r.requestSha256, 'request-hash')
  check(['version', 'policyId', 'proposal', 'entities', 'action', 'actionDate', 'asOf']
    .every(k => same(q[k], r[k])), 'request-terms')
  const visible = q.evidence.filter(x => x.access === 'review' && x.recordedOn <= q.asOf)
  sameSet([...observations.keys()], keys(visible), 'visibility')
  for (const x of visible) {
    const o = observations.get(x.id)
    check(['role', 'link', 'source', 'kind', 'method', 'issuer', 'recordedOn', 'value', 'validFrom',
      'validThrough', 'disclose', 'origin', 'limit', 'reviewer'].every(k => x[k] === o[k])
      && hash(x.scope) === o.scopeSha256
      && o.withdrawnOn === (x.withdrawnOn && x.withdrawnOn <= q.asOf ? x.withdrawnOn : null), 'source')
    sameSet(o.roots, x.roots ?? [x.origin], 'roots')
    sameSet(o.supersedes, x.supersedes, 'supersedes')
  }
  return true
}

function report(r, bytes) {
  integrity(r)
  const checks = index(r.checks, 'check-id')
  review(r, checks)
  const observations = graph(r, checks)
  controls(r.operations)
  controls(r.components)
  controls(r.regulation)
  controls(r.institutionalIntent.limits)
  if (r.regulation) check(r.regulation.version === 'wse-commerce-regimes/3'
    && r.regulation.knowledge === r.asOf && r.regulation.action === r.actionDate, 'regulation')
  if (r.operations) check(r.operations.known === r.asOf && r.operations.effective === r.actionDate, 'operations')
  const cost = r.calculations.sensitivity?.interruptionWithReplacementMinor ?? null
  if (cost !== null) {
    const n = BigInt(cost)
    check(n >= 0n && n <= 36501000000000000n && (typeof cost === 'string') === (n > 9007199254740991n), 'cents')
  }
  const matched = linkRequest(bytes, r, observations)
  return {checks, summary: {
    digest: r.digest, requestSha256: r.requestSha256, requestMatched: matched,
    implementationSha256: r.reproducibility.implementationSha256, kernelLock: r.reproducibility.kernelLock,
    id: r.proposal.id, revision: r.proposal.revision, action: r.action,
    asOf: r.asOf, actionDate: r.actionDate, retrospective: r.retrospective,
    count: checks.size, blocking: r.blocking, open: r.open, handoff: r.handoff, status: r.status,
    ...(r.calculations.sensitivity ? {interruptionWithReplacementCents: cost?.toString() ?? null} : {})
  }}
}

// Reconstruct the hold from the two reports. Only a prior limit on the
// same right can make an unresolved old balance a binding objection.
function priorStops(p, r, id) {
  if (p.blocking.includes(id)) return true
  const a = p.proposal, b = r.proposal, caps = p.calculations.ceilingComponents ?? {}
  const sameFacility = a.facility === b.facility && a.roles.payer === b.roles.payer
  let limit
  if (a.currency !== b.currency) return false
  switch (id) {
    case 'invoice-balance':
      if (a.invoice === b.invoice && a.contract === b.contract) limit = caps.unpaid
      break
    case 'presentation-match':
      if (a.instrument === b.instrument) limit = p.calculations.bank?.remainingMinor
      break
    case 'capital-stress': if (sameFacility) limit = caps.reserve; break
    case 'capital-cap': if (sameFacility) limit = caps.gross; break
    case 'commitment-limit':
      if (a.order === b.order && a.contract === b.contract) limit = caps.mandate
      break
    case 'security-limit':
      if (a.facility === b.facility && a.invoice === b.invoice && a.lot === b.lot) limit = caps.security
  }
  return Number.isSafeInteger(limit) && b.amountMinor > limit
}

function compare(c, before, after) {
  integrity(c)
  const {current: r, previous: p} = c
  check(r.action === p.action && r.proposal.id === p.proposal.id && r.asOf >= p.asOf
    && ((same(r.proposal, p.proposal) && r.actionDate === p.actionDate) || r.proposal.revision > p.proposal.revision), 'case')
  sameSet(c.added, [...after.keys()].filter(id => !before.has(id)), 'added')
  sameSet(c.removed, [...before.keys()].filter(id => !after.has(id)), 'removed')
  const common = [...after.keys()].filter(id => before.has(id))
  sameSet([...c.unchanged, ...keys(c.reconsidered)], common, 'partition')
  const changes = index(c.reconsidered, 'change-id')
  for (const id of common) {
    const a = before.get(id), b = after.get(id), row = changes.get(id)
    const scope = a.scopeSha256 !== b.scopeSha256
    const basis = a.basisSha256 !== b.basisSha256
    const historical = p.retrospective || r.retrospective
    check(!!row === (scope || basis || historical || a.state !== b.state), 'changed')
    if (row) check(row.before === a.state && row.after === b.state && row.scopeChanged === scope
      && row.basisChanged === basis && row.historical === historical
      && same(row.changedTerms, b.changedTerms ?? []), 'change-detail')
  }
  sameSet(c.retainedSupport, c.unchanged.filter(id => after.get(id).state === 'supported'), 'retained')
  check(unique(c.unresolvedHistory) && c.unresolvedHistory.every(id => before.has(id)), 'history')
  const stop = c.unresolvedHistory.some(id => priorStops(p, r, id))
  const route = stop || r.blocking.length ? 'hold-proposal' :
    (c.unresolvedHistory.length && !r.retrospective ? 'seek-evidence' : r.handoff)
  check(c.handoff === route, 'change-handoff')
}

function question(item) {
  if (!item) return null
  const {id, state, question, zh, rule, reason, owner, next, inputs, refs,
    basisSha256, scopeSha256, requirement, excluded, changedTerms} = item
  return {id, state, question, zh, rule, reason, owner, next, inputs, refs,
    basisSha256, scopeSha256, referenceIds: requirement.referenceIds,
    excluded: excluded ?? [], changedTerms: changedTerms ?? []}
}

export function inspect(bytes, {request, previous, expect, challenge} = {}) {
  const body = parse(bytes)
  const pair = body?.version === 'wse.commerce-change/1'
  check(pair || body?.version === 'wse.commerce/1', 'version')
  check(matches(pair ? contracts.change : contracts.report, body), 'contract')
  check(pair || previous === undefined, 'previous')
  const prior = pair ? report(body.previous, previous) : null
  const current = report(pair ? body.current : body, request)
  if (pair) compare(body, prior.checks, current.checks)
  if (expect !== undefined) check(expect === body.digest, 'pin')
  const receipt = {
    sourceVersion: body.version, sourceDigest: body.digest, externalPin: expect === undefined ? 'absent' : 'matched',
    permissions: closed, audience: 'internal-review', disclosure: 'withhold',
    handoff: body.handoff, current: current.summary
  }
  if (pair) {
    receipt.previous = prior.summary
    receipt.unresolvedHistory = body.unresolvedHistory
    receipt.reconsidered = keys(body.reconsidered)
    receipt.retainedSupport = body.retainedSupport
  }
  if (challenge !== undefined) {
    check(current.checks.has(challenge) || prior?.checks.has(challenge), 'unknown-check')
    receipt.challenge = {sent: false, id: challenge, current: question(current.checks.get(challenge))}
    if (pair) receipt.challenge.previous = question(prior.checks.get(challenge))
  }
  return receipt
}
