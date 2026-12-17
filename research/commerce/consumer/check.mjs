import {inspect} from './inspect.mjs'
import {read, Rejected, requireThat as check} from './wire.mjs'

try {
  const args = process.argv.slice(2)
  const path = args.shift()
  const opts = {}
  const paths = [path]
  check(path && !path.startsWith('--'), 'usage')
  while (args.length) {
    const key = args.shift()
    check(['--request', '--previous', '--expect', '--challenge'].includes(key), 'usage')
    const value = args.shift()
    check(value && !value.startsWith('--') && !Object.hasOwn(opts, key.slice(2)), 'usage')
    if (['--request', '--previous'].includes(key)) paths.push(value)
    opts[key.slice(2)] = value
  }
  check(paths.filter(x => x === '-').length <= 1, 'usage')
  for (const k of ['request', 'previous']) if (Object.hasOwn(opts, k)) opts[k] = read(opts[k])
  console.log(JSON.stringify(inspect(read(path), opts), null, 2))
} catch (err) {
  // Keep untrusted data, local paths and call stacks out of error channels.
  console.error(JSON.stringify({rejected: err instanceof Rejected ? err.message : 'input-or-reader'}))
  process.exitCode = 2
}
