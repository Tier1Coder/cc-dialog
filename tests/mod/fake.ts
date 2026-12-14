// In-memory stand-in for the engine's `$.process`: plays the sidecar's JSON Lines protocol
// (a `spoken` per say; `stop` cuts what is pending) and a model whose reply streams in pieces.
import type { On } from 'claude-code'
import { type Engine, mock } from 'claude-code/testing'

export function fakeSidecar(on: On) {
  const clock = mock.clock(on)
  mock.store(on)
  const out: string[] = []
  const waiting: ((text: string) => void)[] = []
  const emit = (event: object) => {
    const line = `${JSON.stringify(event)}\n`
    const w = waiting.shift()
    return w ? w(line) : out.push(line)
  }
  const fake = {
    emit,
    sent: [] as { cmd?: string; text?: string }[],
    said: [] as string[],
    toasts: [] as string[],
    statuses: [] as (string | undefined)[],
    argv: [] as readonly string[],
    version: '2.1.345',
    env: { CLAUDE_PLUGIN_ROOT: '/plugin' } as Record<string, string>,
    clock,
    closed: 0,
    // Text pieces the model's next step streams.
    pieces: [] as string[],
    // A `say` that stays pending until `stop`, like real playback.
    isSlowSay: false,
    // The `context` of each prompt that entered.
    contexts: [] as (readonly string[] | undefined)[],
  }
  let held = 0
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('command.register', () => ({ value: { command: 'dialog' } }))
  on('session.version', () => ({ value: { version: fake.version } }) as never)
  on('process.hookEnv', () => ({ value: fake.env }))
  on('process.open', (_, e) => {
    fake.argv = e.argv
    emit({ event: 'ready' })
    return { value: { token: 'child' } } as never
  })
  on('process.send', (_, e) => {
    const msg = JSON.parse(e.text)
    fake.sent.push(msg)
    if (msg.cmd === 'stop') {
      for (; held > 0; held--) emit({ event: 'spoken', cut: true })
      emit({ event: 'stopped' })
    } else if (msg.cmd === 'say') {
      fake.said.push(msg.text)
      if (fake.isSlowSay) held++
      else emit({ event: 'spoken' })
    }
    return { value: undefined } as never
  })
  on('process.read', async () => {
    const text = out.length
      ? (out.shift() as string)
      : await new Promise<string>((r) => waiting.push(r))
    return { value: { stream: 'stdout', text } } as never
  })
  on('process.close', () => {
    fake.closed++
    return { value: undefined } as never
  })
  on('ui.status', (_, e) => {
    fake.statuses.push(e.text)
    return { value: undefined } as never
  })
  on('ui.toast', (_, e) => {
    fake.toasts.push(e.text)
    return { value: undefined } as never
  })
  on('session.state', (_, e) => ({ status: e.status }))
  on('tool.call', () => ({ result: {} }) as never)
  on('turn.start', (_, e) => ({ turnId: e.turnId }))
  on('turn.complete', (_, e) => ({ text: e.answer }))
  on('prompt.compose', () => ({ sections: [] }) as never)
  on('prompt.submit', (_, e) => {
    fake.contexts.push(e.context)
    return { text: e.text, context: e.context }
  })
  on('prompt.edit', (_, e) => ({ text: e.text, cursor: e.cursor }))
  on('prompt.change', () => ({}) as never)
  on('ui.key', () => ({}) as never)
  on('turn.abort', () => undefined as never)
  on('turn.step', async function* () {
    for (const text of fake.pieces.splice(0)) yield { kind: 'text', index: 0, text } as never
    return { turnId: 't', index: 0, answer: '', toolUses: [] } as never
  })
  return fake
}

const step = (agentId?: string) => ({ turnId: 't', index: 0, model: 'm', messageCount: 1, agentId })

export const startDialog = async ($: Engine) => {
  await $.session.start({ cwd: '/', surface: 'terminal', isInteractive: true })
  await toggle($)
}

export const toggle = ($: Engine, args = '') =>
  $.command.run({
    command: 'dialog',
    args,
    origin: { kind: 'composer' },
    presentation: { isFullscreen: false, columns: 80 },
  })

/** Run one model step through the hooks; the fake model streams `fake.pieces`. */
export async function stream($: Engine, agentId?: string) {
  const chunks = []
  for await (const c of $.turn.step(step(agentId))) chunks.push(c)
  return chunks
}

export const startTurn = ($: Engine) => $.turn.start({ text: 'hi', turnId: 't' })

export const endTurn = ($: Engine, answer: string, reason = 'answer') =>
  $.turn.complete({
    answer,
    durationMs: 1,
    isAborted: reason === 'aborted',
    turnId: 't',
    reason,
  } as never)
