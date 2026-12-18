/** Bounded JSON reader and validator for two locally pinned CLI exports. */
import { createHash } from 'node:crypto'
import { openSync, closeSync, readSync, readFileSync } from 'node:fs'

export class Rejected extends Error {}
export function requireThat(ok, reason) {
  if (!ok) throw new Rejected(reason)
}

const MAX_BYTES = 2_000_000
export function read(path) {
  const fd = path === '-' ? 0 : openSync(path, 'r')
  const bytes = Buffer.alloc(MAX_BYTES + 1)
  let used = 0
  try {
    while (used <= MAX_BYTES) {
      const n = readSync(fd, bytes, used, bytes.length - used)
      if (!n) break
      used += n
    }
  } finally {
    if (path !== '-') closeSync(fd)
  }
  return bytes.subarray(0, used)
}

// JSON.parse on a whole object would lose duplicate keys and numeric spelling.
// Only individual string tokens are delegated to the native decoder.
export function parse(bytes) {
  requireThat(bytes instanceof Uint8Array && bytes.length <= MAX_BYTES, 'size')
  let text
  try {
    text = new TextDecoder('utf-8', {fatal: true, ignoreBOM: true}).decode(bytes)
  } catch {
    throw new Rejected('utf8')
  }
  let i = 0
  const ws = () => { while (/[ \n\r\t]/.test(text[i] ?? '')) i++ }
  function take(token) {
    ws()
    if (!text.startsWith(token, i)) return false
    i += token.length
    return true
  }
  function match(re) {
    re.lastIndex = i
    const hit = re.exec(text)
    requireThat(hit, 'syntax')
    i = re.lastIndex
    return hit[0]
  }
  function string() {
    ws()
    const s = JSON.parse(match(/"(?:[^"\\\u0000-\u001f]|\\(?:["\\bfnrt/]|u[0-9A-Fa-f]{4}))*"/y))
    requireThat(s.length <= 16384 && [...s].length <= 8192 && s.normalize('NFC') === s
      && !/[\p{Cc}\p{Cf}\p{Cs}]/u.test(s), 'text')
    return s
  }
  function value(depth) {
    requireThat(depth <= 24, 'depth')
    if (take('{')) {
      const obj = Object.create(null)
      let n = 0
      if (take('}')) return obj
      do {
        const k = string()
        requireThat(++n <= 512 && !['__proto__', 'constructor', 'prototype'].includes(k), 'key')
        requireThat(!Object.hasOwn(obj, k), 'duplicate')
        requireThat(take(':'), 'syntax')
        obj[k] = value(depth + 1)
      } while (take(','))
      requireThat(take('}'), 'syntax')
      return obj
    }
    if (take('[')) {
      const a = []
      if (take(']')) return a
      do {
        requireThat(a.length < 2048, 'array')
        a.push(value(depth + 1))
      } while (take(','))
      requireThat(take(']'), 'syntax')
      return a
    }
    if (take('true')) return true
    if (take('false')) return false
    if (take('null')) return null
    if (text[i] === '"') return string()
    const token = match(/-?(?:0|[1-9][0-9]*)/y)
    requireThat(token.length <= 17 && token !== '-0' && Number.isSafeInteger(Number(token)), 'integer')
    return Number(token)
  }
  const result = value(0)
  ws()
  requireThat(i === text.length, 'trailing')
  return result
}

// UTF-8 lexicographic order agrees with scalar order on the admitted strings.
// Building the object text directly also preserves "10" before "2".
export function canonical(v) {
  if (Array.isArray(v)) return '[' + v.map(canonical).join(',') + ']'
  if (v === null || typeof v !== 'object') return JSON.stringify(v)
  const keys = Object.keys(v).sort((a, b) => Buffer.compare(Buffer.from(a), Buffer.from(b)))
  return '{' + keys.map(k => JSON.stringify(k) + ':' + canonical(v[k])).join(',') + '}'
}

const sha256 = bytes => createHash('sha256').update(bytes).digest('hex')
export const hash = value => sha256(canonical(value))

// The schema snapshots are trusted, fixed inputs. Never resolve URIs or run a
// pattern supplied by the report. Re-audit these keywords before changing pins.
function schema(name, pin) {
  const bytes = readFileSync(new URL(name, import.meta.url))
  requireThat(sha256(bytes) === pin, 'contract-pin')
  return JSON.parse(bytes, (_, value) => Object.freeze(value))
}
const change = schema('change.json', '698b56d46062696a20f26c91f617511763ce8195477d70e6356fae700471d23b')
const request = schema('request.json', 'e85553cac1fdd8497aab1edd0e4b5cdb5becd95294934c24d246ba5cb6ebd877')
export const contracts = Object.freeze({change, request, report: change.$defs.report})

function calendar(s) {
  const d = new Date(s + 'T00:00:00.000Z')
  return !s.startsWith('0000') && Number.isFinite(d.valueOf()) && d.toISOString().slice(0, 10) === s
}

const kind = v => v === null ? 'null' : Array.isArray(v) ? 'array'
  : Number.isSafeInteger(v) ? 'integer' : typeof v

// Just the subset used in these two exports. All enum and const values are scalars.
export function matches(s, v) {
  if (typeof s === 'boolean') return s
  if (s.$ref) return s.$ref === '#/$defs/report' && matches(contracts.report, v)
  if (s.anyOf && !s.anyOf.some(a => matches(a, v))) return false
  if (s.oneOf && s.oneOf.filter(a => matches(a, v)).length !== 1) return false
  if (Object.hasOwn(s, 'const') && s.const !== v) return false
  if (s.enum && !s.enum.includes(v)) return false
  if (!s.type) return true
  if (s.type !== kind(v)) return false
  switch (s.type) {
    case 'integer': return !(v < s.minimum || v > s.maximum)
    case 'string': {
      const n = [...v].length
      return !(n < s.minLength || n > s.maxLength) && (!s.pattern || new RegExp(s.pattern).test(v))
        && (!s.format || (s.format === 'date' && calendar(v)))
    }
    case 'array':
      return !(v.length < s.minItems || v.length > s.maxItems)
        && (!s.uniqueItems || new Set(v.map(canonical)).size === v.length)
        && v.every((x, i) => matches(s.prefixItems?.[i] ?? s.items ?? true, x))
    case 'object':
      return !(Object.keys(v).length > s.maxProperties)
        && (s.required ?? []).every(k => Object.hasOwn(v, k))
        && Object.keys(v).every(k => matches(Object.hasOwn(s.properties ?? {}, k)
          ? s.properties[k] : (s.additionalProperties ?? true), v[k]))
    default: return true
  }
}
