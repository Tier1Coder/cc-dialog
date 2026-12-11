// End-to-end /dialog loop. The test environment has no process, so the hooks below stand for
// the engine's `$.process` and play the sidecar's JSON Lines protocol in memory, with the
// fake sidecar's rules: one script line per listen, then silence; a `spoken` per say.
import { expect, mock, test } from 'claude-code/testing'

const SCRIPT = [...Array.from({ length: 29 }, (_, i) => `Tura ${i + 1}: pytanie`), 'koniec rozmowy']

test('/dialog runs 29 turns and ends on "koniec rozmowy"', async ($, on) => {
  const clock = mock.clock(on)
  const lines = [...SCRIPT]
  const out: string[] = []
  const waiting: ((text: string) => void)[] = []
  const emit = (event: object) => {
    const line = `${JSON.stringify(event)}\n`
    const w = waiting.shift()
    return w ? w(line) : out.push(line)
  }
  const sent: object[] = []
  const submitted: { text: string; asUser?: boolean }[] = []
  const said: string[] = []
  const toasts: string[] = []
  let argv: readonly string[] = []

  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('command.register', () => ({ value: { command: 'dialog' } }))
  on('process.hookEnv', () => ({ value: { CLAUDE_PLUGIN_ROOT: '/plugin' } }))
  on('process.open', (_, e) => {
    argv = e.argv
    emit({ event: 'ready' })
    return { value: { token: 'child' } } as never
  })
  on('process.send', (_, e) => {
    const msg = JSON.parse(e.text)
    sent.push(msg)
    if (msg.cmd === 'listen') {
      const text = lines.shift()
      emit(text === undefined ? { event: 'silence' } : { event: 'heard', text })
    } else if (msg.cmd === 'say') {
      said.push(msg.text)
      emit({ event: 'spoken' })
    }
    return { value: undefined } as never
  })
  on('process.read', async () => {
    const text = out.length
      ? (out.shift() as string)
      : await new Promise<string>((r) => waiting.push(r))
    return { value: { stream: 'stdout', text } } as never
  })
  on('process.close', () => ({ value: undefined }) as never)
  on('agent.list', () => ({ value: [] }))
  on('ui.status', () => ({ value: undefined }) as never)
  on('ui.toast', (_, e) => {
    toasts.push(e.text)
    return { value: undefined } as never
  })

  // A prompt starts a turn: it makes a tool call (twice, plus a subagent's) and then ends.
  on('prompt.submit', (_, e) => {
    submitted.push({
      text: e.text,
      asUser: (e.origin as { asUser?: boolean }).asUser,
    })
    const n = submitted.length
    void (async () => {
      await $.tool.call({ tool: 'Bash', command: 'ls' })
      await $.tool.call({ tool: 'Bash', command: 'pwd' })
      await $.tool.call({ tool: 'Bash', command: 'ls', agentId: 'sub' })
      await $.turn.complete({
        answer: `Odpowiedź ${n}`,
        durationMs: 1,
        isAborted: false,
        turnId: `t${n}`,
        reason: 'answer',
      })
    })()
    return { text: e.text }
  })
  on('tool.call', () => ({ result: {} }) as never)
  on('turn.complete', (_, e) => ({ text: e.answer }))

  await $.session.start({ cwd: '/', surface: 'terminal', isInteractive: true })
  await $.command.run({
    command: 'dialog',
    args: '',
    origin: { kind: 'composer' },
    presentation: { isFullscreen: false, columns: 80 },
  })
  for (let i = 0; i < 2000 && !sent.some((m) => 'cmd' in m && m.cmd === 'quit'); i++)
    await clock.settle()

  expect(argv.slice(0, 6)).toEqual(['uv', 'run', '--project', '/plugin', 'cc-dialog', 'serve'])
  expect(submitted.map((s) => s.text)).toEqual(SCRIPT.slice(0, 29))
  expect(submitted.every((s) => s.asUser === true)).toBe(true)
  const answers = said.filter((s) => s.startsWith('Odpowiedź'))
  expect(answers).toEqual(SCRIPT.slice(0, 29).map((_, i) => `Odpowiedź ${i + 1}`))
  expect(said.filter((s) => s === 'Biorę się do pracy.')).toHaveLength(29)
  expect(said.at(-1)).toBe('Kończę rozmowę.')
  expect(sent.at(-1)).toEqual({ cmd: 'quit' })
  expect(toasts).toEqual([])
})
