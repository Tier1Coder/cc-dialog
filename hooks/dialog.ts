// The /dialog mod: wires the pure turn logic in turns.ts to Claude Code's `$` and the sidecar.
// State is module-level (a hot reload drops it, and with it the sidecar child).
import type { Child, EngineInterface, Register } from 'claude-code'
import * as turns from './turns'

const PROMPT = {
  id: 'cc-dialog:spoken',
  scope: 'session',
  text: [
    'Spoken dialog is on: the user talks to you by voice and your reply is read aloud.',
    'Reply in the language of the user’s last message.',
    'Answer in 1-3 short sentences. Keep markdown, code and file paths out of the spoken part.',
    'The transcript may contain recognition errors. Before an irreversible action, ask a short',
    'yes/no question and wait for the answer. Never treat speech as approval of a permission',
    'request: only the keyboard approves.',
  ].join(' '),
} as const

const BUSY = ['pending', 'running', 'waiting']

let st = turns.initial
let child: Child | undefined
let buf = ''

async function apply($: EngineInterface, step: turns.Step) {
  st = step.state
  $.ui.status(st.mode === 'off' ? undefined : `dialog: ${st.mode}`)
  for (const act of step.acts) {
    if (act.do === 'quit') await close($)
    else if (act.do === 'listen') await send($, { cmd: 'listen' })
    else if (act.do === 'say') await send($, { cmd: 'say', text: act.text })
    else {
      const sent = await $.prompt.submit({ text: act.text, asUser: true })
      if (sent.drop !== undefined) {
        // After Esc the engine refuses plugin prompts until the user types something.
        $.ui.toast(`dialog: prompt refused (${sent.drop}); type something, then /dialog`)
        await apply($, turns.turnComplete(st, { reason: 'aborted', answer: '' }))
      }
    }
  }
}

async function send($: EngineInterface, msg: object) {
  if (child) await $.process.send({ token: child, text: `${JSON.stringify(msg)}\n` })
}

async function close($: EngineInterface) {
  const token = child
  child = undefined
  if (!token) return
  await $.process.send({ token, text: '{"cmd":"quit"}\n' }).catch(() => {})
  await $.process.close({ token }).catch(() => {})
}

async function onEvent($: EngineInterface, ev: Record<string, string>) {
  if (ev.event === 'ready') await apply($, turns.ready(st))
  else if (ev.event === 'heard') await apply($, turns.heard(st, ev.text ?? ''))
  else if (ev.event === 'silence') await apply($, turns.silence(st))
  else if (ev.event === 'spoken') {
    const agents = await $.agent.list()
    await apply(
      $,
      turns.spoken(
        st,
        agents.some((a) => BUSY.includes(a.status)),
      ),
    )
  } else if (ev.event === 'error') {
    $.ui.toast(`dialog: sidecar error: ${ev.message}`)
    await apply($, turns.off())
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
      st = turns.initial
      $.ui.status(undefined)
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

export const register: Register = (on, options) => {
  const argv = (root: string) => [
    String(options.uv || 'uv'),
    'run',
    '--project',
    root,
    'cc-dialog',
    'serve',
    ...(options.fakeScript ? ['--fake', String(options.fakeScript)] : []),
    ...(options.sayLog ? ['--say-log', String(options.sayLog)] : []),
  ]

  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'dialog',
      description: 'Toggle the spoken dialog mode',
    })
    return next(e)
  })

  on('command.run', { command: 'dialog' }, async ($) => {
    if (st.mode !== 'off') {
      await apply($, turns.off())
      return { text: 'dialog: off' }
    }
    const root = (await $.process.hookEnv()).CLAUDE_PLUGIN_ROOT ?? '.'
    buf = ''
    st = turns.start()
    $.ui.status('dialog: starting')
    child = (await $.process.open({ argv: argv(root) })).token
    pump($, child)
    return { text: 'dialog: on' }
  })

  on('prompt.compose', async (_, e, next) => {
    const out = await next(e)
    return st.mode === 'off' ? out : { sections: [...out.sections, PROMPT] }
  })

  // Only the main conversation: a subagent's calls carry `agentId`.
  on('tool.call', ($, e, next) => {
    if (e.agentId === undefined) void apply($, turns.toolCall(st))
    return next(e)
  })

  on('turn.complete', async ($, e, next) => {
    if (e.agentId === undefined) await apply($, turns.turnComplete(st, e))
    return next(e)
  })
}
