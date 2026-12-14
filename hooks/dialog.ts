// The /dialog mod: reads Claude's replies aloud through the sidecar (speech input is Claude Code's
// own /voice). Turn state is module-level (a hot reload drops it; the engine ends the sidecar
// child at a reload). Only "read-aloud is on" lives in `$.state`, so the new copy starts a sidecar.
/// <reference path="../types/index.d.ts" />
import { atom, type Child, type EngineInterface, type Register, read, update } from 'claude-code'
import * as turns from './turns'

type Choice = 'pl' | 'en' | 'auto'
const CHOICES: readonly string[] = ['pl', 'en', 'auto']
const NAMES: Record<Choice, string> = {
  pl: 'Polish',
  en: 'English',
  auto: 'auto: replies follow your language',
}
const USAGE = 'usage: /dialog [pl|en|auto|mute]'

const saved = atom(
  { plugin: 'cc-dialog', key: 'saved' } as const,
  { isOn: false, isMuted: false, lang: 'auto' as Choice },
  { shape: 'saved-3' }, // a value stored under an older tag reads as the initial one
)
const remember = ($: EngineInterface, isOn: boolean) =>
  update($, saved, () => ({ isOn, isMuted, lang: choice }))

// Rides on every prompt (not the cached system section), so a mid-conversation switch applies at once.
const REPLY_NOTE = {
  pl: 'cc-dialog read-aloud: reply in Polish (the person chose /dialog pl); this overrides earlier language instructions.',
  en: 'cc-dialog read-aloud: reply in English (the person chose /dialog en); this overrides earlier language instructions.',
  auto: 'cc-dialog read-aloud: reply in the language of this message.',
}
const prompt = () => ({
  id: 'cc-dialog:spoken',
  scope: 'session' as const,
  text: [
    'Read-aloud is on: your reply is spoken to the user.',
    'Answer in 1-2 short sentences, about 30 words at most; give more only when asked.',
    'Keep markdown, code and file paths out of the spoken part.',
    'Write for the ear: no abbreviations or symbols (write "złotych", "około", "od 4500 do 5000", not "zł", "ok.", "4500–5000").',
    'Write numbers, dates, times, units and currencies so they read naturally aloud, in words where grammar matters (Polish: correct case, e.g. "o czternastej", "od dwóch do trzech godzin").',
    'When mixing languages, switch at clause boundaries, not for single words, unless the user mixes words themselves.',
  ].join(' '),
})

// Minimum Claude Code version.
const MIN_VERSION = '2.1.340'

let child: Child | undefined
let buf = ''
let lang = 'pl' // the startup option: the sidecar's default and, for auto, the notices' language
let choice: Choice = 'auto' // what /dialog chose: pl, en, or auto (replies follow the user)
let text = turns.empty // reply text not yet sent
let isNoticed = false
let isAsking = false
let isMuted = false // temporary mute: the sidecar keeps running, nothing is sent to it
let isStreamed = false
let notice: string | undefined // a sidecar status (e.g. a model download) shown until `ready`
let pending = 0 // says sent, `spoken` not yet received

// Numeric compare of major.minor.patch; a suffix such as `-dev.2026...` is ignored.
const parts = (v: string) => (v.split('-')[0] ?? '').split('.').map(Number)
const older = (a: string, b: string) => {
  const [x, y] = [parts(a), parts(b)]
  for (let i = 0; i < 3; i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) < (y[i] || 0)
  return false
}

// The language of say's ambiguous text and of the notices: the choice, else the startup option.
const spoken = () => (choice === 'auto' ? lang : choice)

const status = ($: EngineInterface) =>
  $.ui.status(
    child
      ? notice
        ? `dialog: ${notice}`
        : isMuted
          ? `dialog: muted · ${choice.toUpperCase()}`
          : pending > 0
            ? `dialog: speaking · ${choice.toUpperCase()}`
            : `dialog: on · ${choice.toUpperCase()}`
      : undefined,
  )

async function send($: EngineInterface, msg: object) {
  if (child) await $.process.send({ token: child, text: `${JSON.stringify(msg)}\n` })
}

async function say($: EngineInterface, line: string) {
  if (isMuted) return
  pending++
  status($)
  await send($, { cmd: 'say', text: line, lang: spoken() })
}

// The person starts a new prompt: cut the speech now and drop what is not yet sent.
async function stop($: EngineInterface) {
  text = turns.empty
  if (pending > 0) await send($, { cmd: 'stop' })
}

// Mute cuts the speech now; later sentences are split as usual but dropped, so unmuting
// resumes with the next whole sentence.
async function toggleMute($: EngineInterface) {
  isMuted = !isMuted
  await stop($)
  status($)
  await remember($, true)
  $.ui.toast(isMuted ? 'dialog: muted (ctrl+q to unmute)' : 'dialog: unmuted')
}

async function close($: EngineInterface) {
  const token = child
  child = undefined
  notice = undefined
  pending = 0
  text = turns.empty
  isMuted = false
  status($)
  await remember($, false)
  if (!token) return
  await $.process.send({ token, text: '{"cmd":"quit"}\n' }).catch(() => {})
  await $.process.close({ token }).catch(() => {})
}

async function speak($: EngineInterface, chunk: string, isFinal = false) {
  const r = turns.feed(text, chunk, isFinal)
  text = r.buf
  for (const line of r.out) await say($, line)
}

async function onEvent($: EngineInterface, ev: Record<string, string>) {
  if (ev.event === 'status') {
    notice = ev.message
    status($)
  } else if (ev.event === 'ready') {
    notice = undefined
    status($)
  } else if (ev.event === 'spoken') {
    pending = Math.max(0, pending - 1)
    status($)
  } else if (ev.event === 'error') {
    $.ui.toast(`dialog: sidecar error: ${ev.message}`)
    await close($)
  }
}

// Work that outlives a dispatch (reference.md): a hook's budget would cut a read held open,
// so the read loop is a chain of `$.clock.after` timers started when the sidecar opens. Each
// dispatch awaits one `$.process.read` (a `$` call in flight does not use up the budget),
// handles it, and arms the next timer; the chain ends when `child` no longer names its child.
function pump($: EngineInterface, mine: Child) {
  $.clock.after(0, async () => {
    const piece = await $.process.read({ token: mine }).catch(() => undefined)
    if (child !== mine) return
    if (!piece || 'exit' in piece) {
      child = undefined
      await close($)
      $.ui.toast('dialog: sidecar exited')
      return
    }
    if (piece.stream === 'stdout' && 'text' in piece) {
      buf += piece.text
      for (let i = buf.indexOf('\n'); i >= 0; i = buf.indexOf('\n')) {
        const line = buf.slice(0, i).trim()
        buf = buf.slice(i + 1)
        if (line) await onEvent($, JSON.parse(line)).catch((e) => $.ui.toast(`dialog: ${e}`))
      }
    } // stderr is the sidecar's own log: dropped
    if (child === mine) pump($, mine)
  })
}

type Options = Parameters<Register>[1]

async function launch($: EngineInterface, options: Options) {
  const env = await $.process.hookEnv()
  lang = String(options.language || 'pl')
  buf = ''
  notice = undefined
  pending = 0
  text = turns.empty
  await remember($, true)
  const argv = [
    String(options.uv || 'uv'),
    'run',
    '--project',
    env.CLAUDE_PLUGIN_ROOT ?? '.',
    'cc-dialog',
    'serve',
    '--lang',
    lang,
    ...(options.sayLog
      ? ['--fake', '--say-log', String(options.sayLog)]
      : env.CLAUDE_PLUGIN_DATA
        ? ['--timings', `${env.CLAUDE_PLUGIN_DATA}/timings.jsonl`]
        : []),
  ]
  child = (await $.process.open({ argv })).token
  status($)
  pump($, child)
}

export const register: Register = (on, options) => {
  on('session.start', async ($, e, next) => {
    // After a reload or an update the module state is gone but `$.state` is not: carry on.
    const was = await read($, saved)
    if (!child && was.isOn) {
      isMuted = was.isMuted
      choice = was.lang
      await launch($, options)
      $.ui.toast('dialog: restored after reload')
    }
    await $.command.register({
      name: 'dialog',
      description: 'Toggle reading replies aloud',
      argumentHint: '[pl|en|auto|mute]',
    })
    return next(e)
  })

  on('command.run', { command: 'dialog' }, async ($, e) => {
    const arg = e.args.trim().toLowerCase()
    if (arg === 'mute') {
      if (!child) return { text: 'dialog: off (run /dialog first)' }
      await toggleMute($)
      return { text: isMuted ? 'dialog: muted' : 'dialog: unmuted' }
    }
    if (arg && !CHOICES.includes(arg)) return { text: USAGE }
    if (child && !arg) {
      await close($)
      return { text: 'dialog: off' }
    }
    if (arg) {
      choice = arg as Choice
      await $.store.set('language', choice)
      if (child) {
        status($)
        await remember($, true)
        return { text: `dialog: language ${NAMES[choice]}` }
      }
    } else {
      const stored = await $.store.get('language')
      choice = CHOICES.includes(String(stored)) ? (stored as Choice) : 'auto'
    }
    const { version } = await $.session.version()
    if (older(version, MIN_VERSION)) {
      $.ui.toast(`dialog: needs Claude Code ${MIN_VERSION} or newer, found ${version}`)
      return { text: 'dialog: unsupported Claude Code version' }
    }
    await launch($, options)
    return { text: `dialog: on (${NAMES[choice]})` }
  })

  on('prompt.compose', async (_, e, next) => {
    const out = await next(e)
    return child ? { sections: [...out.sections, prompt()] } : out
  })

  // A new prompt cuts the speech: a submit, a draft change (dictation inserts text), or Space,
  // which is passed on so Claude Code's hold-to-talk still works.
  on('prompt.submit', async ($, e, next) => {
    await stop($)
    if (!child || e.command || e.isMeta) return next(e)
    return next({ ...e, context: [...(e.context ?? []), REPLY_NOTE[choice]] })
  })
  on('prompt.change', async ($, e, next) => {
    await stop($)
    return next(e)
  })
  on('prompt.edit', async ($, e, next) => {
    await stop($)
    return next(e)
  })
  on('ui.key', { component: 'Prompt', key: 'space' }, async ($, e, next) => {
    await stop($)
    return next(e)
  })
  // Mute keys, taken only while on (checked live): `ctrl+q`, and the chord `ctrl+x v`.
  // `ctrl+x m` is the engine's own voice:callMute chord and never reaches a mod; `ctrl+x ctrl+v`
  // and `ctrl+x V` do not arrive either.
  on('ui.key', { component: 'Prompt', key: 'q', ctrl: true }, async ($, e, next) => {
    if (!child) return next(e)
    await toggleMute($)
    return {}
  })
  on('ui.key', { component: 'Prompt', key: 'ctrl+x v' }, async ($, e, next) => {
    if (!child) return next(e)
    await toggleMute($)
    return {}
  })
  on('turn.abort', async ($, e, next) => {
    await stop($)
    return next(e)
  })

  on('turn.start', (_, e, next) => {
    if (e.agentId === undefined) {
      text = turns.empty
      isNoticed = false
      isStreamed = false
    }
    return next(e)
  })

  // The main thread's reply streams in pieces: each complete sentence is said at once.
  on('turn.step', async function* ($, e, next) {
    for await (const c of next(e)) {
      if (child && e.agentId === undefined && c.kind === 'text') {
        isStreamed = true
        await speak($, c.text)
      }
      yield c
    }
  })

  // Speech never approves: the prompt is only announced, the keyboard answers it.
  on('session.state', async ($, e, next) => {
    const asking = e.status === 'waiting' && e.waitingFor === 'permission prompt'
    if (child && asking && !isAsking) await say($, turns.texts(spoken()).permission)
    isAsking = asking
    return next(e)
  })

  // Only the main conversation: a subagent's calls carry `agentId`.
  on('tool.call', async ($, e, next) => {
    if (child && e.agentId === undefined && !isNoticed) {
      isNoticed = true
      await say($, turns.texts(spoken()).work)
    }
    return next(e)
  })

  on('turn.complete', async ($, e, next) => {
    if (child && e.agentId === undefined) {
      if (e.reason !== 'answer') await stop($)
      else await speak($, isStreamed ? '' : e.answer, true) // no stream seen: say the whole answer
    }
    return next(e)
  })
}
