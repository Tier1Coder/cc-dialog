// End-to-end /dialog read-aloud against the in-memory sidecar of fake.ts.
import { expect, test } from 'claude-code/testing'
import { endTurn, fakeSidecar, startDialog, startTurn, stream, toggle } from './fake'

const cmds = (fake: ReturnType<typeof fakeSidecar>) => fake.sent.map((m) => m.cmd)
const stops = (fake: ReturnType<typeof fakeSidecar>) => fake.sent.filter((m) => m.cmd === 'stop')

test('the reply streams as sentences, in order, without code blocks', async ($, on) => {
  const fake = fakeSidecar(on)
  const { clock } = fake
  await startDialog($)
  expect(fake.argv).toEqual([
    'uv',
    'run',
    '--project',
    '/plugin',
    'cc-dialog',
    'serve',
    '--lang',
    'pl',
  ])
  await startTurn($)
  fake.pieces = [
    'Pierwsze zdanie. Drug',
    'ie zdanie! Oto kod: ```py\nx = 1. y\n``',
    '`\nTrzecie zdanie',
  ]
  await stream($)
  // Complete sentences go out before the turn ends; the rest only at its end.
  expect(fake.said).toEqual(['Pierwsze zdanie.', 'Drugie zdanie!', 'Oto kod:'])
  await endTurn($, 'ignored')
  await clock.settle()
  expect(fake.said.at(-1)).toBe('Trzecie zdanie')
  expect(fake.said).toHaveLength(4)
  expect(fake.statuses.at(-1)).toBe('dialog: on · AUTO')
})

test('a subagent step is not spoken; a turn without a stream says the answer', async ($, on) => {
  const fake = fakeSidecar(on)
  await startDialog($)
  await startTurn($)
  fake.pieces = ['Cicho. Sza.']
  await stream($, 'sub')
  expect(fake.said).toEqual([])
  await endTurn($, 'Cała odpowiedź.')
  expect(fake.said).toEqual(['Cała odpowiedź.'])
})

test(
  'the work notice is said once per turn, in the configured language',
  { options: { language: 'en' } },
  async ($, on) => {
    const fake = fakeSidecar(on)
    await startDialog($)
    await startTurn($)
    await $.tool.call({ tool: 'Bash', command: 'ls' })
    await $.tool.call({ tool: 'Bash', command: 'pwd' })
    await $.tool.call({ tool: 'Bash', command: 'ls', agentId: 'sub' })
    expect(fake.said).toEqual(['Working on it.'])
    expect(fake.argv.slice(-2)).toEqual(['--lang', 'en'])
    await startTurn($)
    await $.tool.call({ tool: 'Bash', command: 'ls' })
    expect(fake.said).toHaveLength(2)
  },
)

test('a permission prompt is announced once', async ($, on) => {
  const fake = fakeSidecar(on)
  await startDialog($)
  await $.session.state({ status: 'waiting', waitingFor: 'permission prompt' })
  await $.session.state({ status: 'waiting', waitingFor: 'permission prompt' })
  await $.session.state({ status: 'busy' })
  await $.session.state({ status: 'waiting', waitingFor: 'input needed' })
  expect(fake.said).toEqual(['Potrzebuję Twojej zgody na klawiaturze.'])
})

test('a new prompt and an aborted turn stop the speech', async ($, on) => {
  const fake = fakeSidecar(on)
  const { clock } = fake
  fake.isSlowSay = true
  await startDialog($)
  const speaking = async () => {
    await startTurn($)
    fake.pieces = ['Mówię dalej. Jeszcze']
    await stream($)
    await clock.settle()
    expect(fake.statuses.at(-1)).toBe('dialog: speaking · AUTO')
  }
  await speaking()
  await $.prompt.submit({ text: 'nowe', asUser: false } as never)
  await clock.settle()
  expect(stops(fake)).toHaveLength(1)
  expect(fake.statuses.at(-1)).toBe('dialog: on · AUTO')

  await speaking()
  await endTurn($, '', 'aborted')
  expect(stops(fake)).toHaveLength(2)

  // Nothing speaking: no stop is sent.
  await clock.settle()
  await $.prompt.submit({ text: 'x', asUser: false } as never)
  expect(stops(fake)).toHaveLength(2)
})

test('toggling off sends quit, closes the process and clears the status', async ($, on) => {
  const fake = fakeSidecar(on)
  const { clock } = fake
  await startDialog($)
  await clock.settle()
  expect(fake.statuses.at(-1)).toBe('dialog: on · AUTO')
  await toggle($)
  await clock.settle()
  expect(cmds(fake).at(-1)).toBe('quit')
  expect(fake.closed).toBe(1)
  expect(fake.statuses.at(-1)).toBeUndefined()
  await startTurn($)
  fake.pieces = ['Cisza.']
  await stream($)
  await endTurn($, 'Cisza.')
  expect(fake.said).toEqual([])
})

test('a status event shows in the status line until ready', async ($, on) => {
  const fake = fakeSidecar(on)
  const { clock } = fake
  await startDialog($)
  await clock.settle()
  fake.emit({ event: 'status', message: 'downloading voice model (~130 MB)' })
  await clock.settle()
  expect(fake.statuses.at(-1)).toBe('dialog: downloading voice model (~130 MB)')
  fake.emit({ event: 'ready' })
  await clock.settle()
  expect(fake.statuses.at(-1)).toBe('dialog: on · AUTO')
})

test('a sidecar error shows a toast and turns read-aloud off', async ($, on) => {
  const fake = fakeSidecar(on)
  const { clock } = fake
  fake.emit({ event: 'error', message: 'boom' })
  await startDialog($)
  for (let i = 0; i < 50 && !cmds(fake).includes('quit'); i++) await clock.settle()
  expect(fake.toasts).toEqual(['dialog: sidecar error: boom'])
  expect(cmds(fake).at(-1)).toBe('quit')
})

test('/dialog refuses an older Claude Code and starts no sidecar', async ($, on) => {
  const fake = fakeSidecar(on)
  fake.version = '2.1.339'
  await startDialog($)
  expect(fake.toasts).toEqual(['dialog: needs Claude Code 2.1.340 or newer, found 2.1.339'])
  expect(fake.argv).toEqual([])
})

test('a dev suffix on the minimum version is accepted', async ($, on) => {
  const fake = fakeSidecar(on)
  fake.version = '2.1.340-dev.20261211.t101500.sha1a2b3c4'
  await startDialog($)
  expect(fake.toasts).toEqual([])
  expect(fake.argv).not.toEqual([])
})

// A reload keeps `$.state` and drops the module: the plugin reads what the host still holds.
const hostHolds = (on: Parameters<typeof fakeSidecar>[0], isOn: boolean) => {
  let isFirst = true
  on('state.get', { plugin: 'cc-dialog' }, (_, e, next) => {
    if (!isFirst) return next(e)
    isFirst = false
    return {
      value: {
        value: { shape: 'saved-3', value: { isOn, isMuted: false, lang: 'auto' } },
        version: 1,
      },
    } as never
  })
}

test('a reload with read-aloud on starts a fresh sidecar', async ($, on) => {
  const fake = fakeSidecar(on)
  const { clock } = fake
  hostHolds(on, true)
  await $.session.start({ cwd: '/', surface: 'terminal', isInteractive: true })
  await clock.settle()
  expect(fake.argv.slice(0, 2)).toEqual(['uv', 'run'])
  expect(fake.toasts).toEqual(['dialog: restored after reload'])
  expect(fake.statuses.at(-1)).toBe('dialog: on · AUTO')
})

test('a reload with read-aloud off starts nothing', async ($, on) => {
  const fake = fakeSidecar(on)
  const { clock } = fake
  hostHolds(on, false)
  await $.session.start({ cwd: '/', surface: 'terminal', isInteractive: true })
  await clock.settle()
  expect(fake.argv).toEqual([])
  expect(fake.toasts).toEqual([])
})

// `ui.key` cannot be raised from a test's `$`, so the mute is driven by its command twin.
const muteKey = ($: Parameters<typeof toggle>[0]) =>
  $.command.run({
    command: 'dialog',
    args: 'mute',
    origin: { kind: 'composer' },
    presentation: { isFullscreen: false, columns: 80 },
  })

test('muting: speech stops, later sentences and notices are dropped', async ($, on) => {
  const fake = fakeSidecar(on)
  const { clock } = fake
  fake.isSlowSay = true
  await startDialog($)
  await startTurn($)
  fake.pieces = ['Mówię. Jeszcze']
  await stream($)
  await clock.settle()
  expect(fake.statuses.at(-1)).toBe('dialog: speaking · AUTO')
  await muteKey($)
  await clock.settle()
  expect(stops(fake)).toHaveLength(1)
  expect(fake.statuses.at(-1)).toBe('dialog: muted · AUTO')
  expect(fake.toasts.at(-1)).toBe('dialog: muted (ctrl+q to unmute)')
  const said = fake.said.length
  fake.pieces = [' zdanie. Kolejne zdanie. ']
  await stream($)
  await $.tool.call({ tool: 'Bash', command: 'ls' })
  await $.session.state({ status: 'waiting', waitingFor: 'permission prompt' })
  await endTurn($, '')
  expect(fake.said).toHaveLength(said)
  expect(fake.statuses.at(-1)).toBe('dialog: muted · AUTO')
})

test('unmuting resumes with the next sentence, not the muted ones', async ($, on) => {
  const fake = fakeSidecar(on)
  await startDialog($)
  await startTurn($)
  await muteKey($)
  fake.pieces = ['Ciche zdanie. Drugie ciche. ']
  await stream($)
  await muteKey($)
  expect(fake.toasts.at(-1)).toBe('dialog: unmuted')
  expect(fake.statuses.at(-1)).toBe('dialog: on · AUTO')
  fake.pieces = ['Głośne zdanie. Dalej']
  await stream($)
  expect(fake.said).toEqual(['Głośne zdanie.'])
})

test('/dialog mute toggles too; /dialog off clears the mute', async ($, on) => {
  const fake = fakeSidecar(on)
  const { clock } = fake
  const run = (args: string) =>
    $.command.run({
      command: 'dialog',
      args,
      origin: { kind: 'composer' },
      presentation: { isFullscreen: false, columns: 80 },
    })
  await startDialog($)
  expect((await run('mute')) as never).toEqual({ text: 'dialog: muted' })
  expect(fake.statuses.at(-1)).toBe('dialog: muted · AUTO')
  await toggle($)
  await clock.settle()
  expect(fake.statuses.at(-1)).toBeUndefined()
  await toggle($)
  await clock.settle()
  expect(fake.statuses.at(-1)).toBe('dialog: on · AUTO')
})

test('a reload restores the mute', async ($, on) => {
  const fake = fakeSidecar(on)
  const { clock } = fake
  let isFirst = true
  on('state.get', { plugin: 'cc-dialog' }, (_, e, next) => {
    if (!isFirst) return next(e)
    isFirst = false
    return {
      value: {
        value: { shape: 'saved-3', value: { isOn: true, isMuted: true, lang: 'auto' } },
        version: 1,
      },
    } as never
  })
  await $.session.start({ cwd: '/', surface: 'terminal', isInteractive: true })
  await clock.settle()
  expect(fake.statuses.at(-1)).toBe('dialog: muted · AUTO')
})

const prompts = async ($: Parameters<typeof toggle>[0]) =>
  (
    await $.prompt.compose({
      model: 'm',
      promptModel: 'm',
      surfaces: [],
      outputStyle: null,
      tools: [],
      traits: [],
    } as never)
  ).sections.map((s: { text: string }) => s.text)
const note = (lang: string) =>
  lang === 'auto'
    ? 'cc-dialog read-aloud: reply in the language of this message.'
    : `cc-dialog read-aloud: reply in ${lang === 'pl' ? 'Polish' : 'English'} (the person chose /dialog ${lang}); this overrides earlier language instructions.`

for (const [arg, reply, lang] of [
  ['pl', 'dialog: on (Polish)', 'pl'],
  ['en', 'dialog: on (English)', 'en'],
  ['auto', 'dialog: on (auto: replies follow your language)', 'pl'],
] as const) {
  test(`/dialog ${arg} turns on with its prompt note and say lang`, async ($, on) => {
    const fake = fakeSidecar(on)
    expect(await toggle($, arg)).toEqual({ text: reply } as never)
    expect(fake.statuses.at(-1)).toBe(`dialog: on · ${arg.toUpperCase()}`)
    await $.prompt.submit({ text: 'hi', asUser: false } as never)
    expect(fake.contexts.at(-1)).toEqual([note(arg)])
    await startTurn($)
    await $.tool.call({ tool: 'Bash', command: 'ls' })
    expect(fake.sent.at(-1)).toMatchObject({ cmd: 'say', lang })
  })
}

test('auto sends the startup language on say', { options: { language: 'en' } }, async ($, on) => {
  const fake = fakeSidecar(on)
  await toggle($, 'auto')
  await startTurn($)
  await $.tool.call({ tool: 'Bash', command: 'ls' })
  expect(fake.sent.at(-1)).toMatchObject({ cmd: 'say', lang: 'en' })
})

test('the system section carries no reply-language rule', async ($, on) => {
  fakeSidecar(on)
  await toggle($, 'en')
  const [text] = await prompts($)
  expect(text).not.toMatch(/reply in|reply-language/i)
})

test('switching while on changes the note on the next prompt', async ($, on) => {
  const fake = fakeSidecar(on)
  await toggle($, 'en')
  await $.prompt.submit({ text: 'a', asUser: false } as never)
  await toggle($, 'pl')
  await $.prompt.submit({ text: 'b', asUser: false } as never)
  expect(fake.contexts).toEqual([[note('en')], [note('pl')]])
})

test('slash commands and meta prompts get no note', async ($, on) => {
  const fake = fakeSidecar(on)
  await toggle($, 'en')
  await $.prompt.submit({ text: 'm', asUser: false, isMeta: true } as never)
  expect(fake.contexts.at(-1)).toBeUndefined()
  await $.prompt.submit({ text: '/x', asUser: false, command: { name: 'x' } } as never)
  expect(fake.contexts).toEqual([undefined, undefined])
})

test('no note while off', async ($, on) => {
  const fake = fakeSidecar(on)
  await $.session.start({ cwd: '/', surface: 'terminal', isInteractive: true })
  await $.prompt.submit({ text: 'a', asUser: false } as never)
  expect(fake.contexts.at(-1)).toBeUndefined()
})

test('switching the language while on restarts nothing', async ($, on) => {
  const fake = fakeSidecar(on)
  await toggle($, 'pl')
  const argv = fake.argv
  expect(await toggle($, 'en')).toEqual({ text: 'dialog: language English' } as never)
  expect(fake.statuses.at(-1)).toBe('dialog: on · EN')
  expect(cmds(fake)).not.toContain('quit')
  expect(fake.closed).toBe(0)
  expect(fake.argv).toBe(argv)
  await $.prompt.submit({ text: 'x', asUser: false } as never)
  expect(fake.contexts.at(-1)).toEqual([note('en')])
})

test('/dialog alone reuses the last chosen language, across sessions', async ($, on) => {
  const fake = fakeSidecar(on)
  await toggle($, 'en')
  await toggle($) // off
  expect(fake.statuses.at(-1)).toBeUndefined()
  expect(await toggle($)).toEqual({ text: 'dialog: on (English)' } as never)
  expect(fake.statuses.at(-1)).toBe('dialog: on · EN')
})

test('/dialog alone defaults to auto when nothing is stored', async ($, on) => {
  fakeSidecar(on)
  expect(await toggle($)).toEqual({
    text: 'dialog: on (auto: replies follow your language)',
  } as never)
})

test('an unknown argument gets the usage line and changes nothing', async ($, on) => {
  const fake = fakeSidecar(on)
  expect(await toggle($, 'de')).toEqual({ text: 'usage: /dialog [pl|en|auto|mute]' } as never)
  expect(fake.argv).toEqual([])
  await toggle($, 'pl')
  expect(await toggle($, 'fr')).toEqual({ text: 'usage: /dialog [pl|en|auto|mute]' } as never)
  expect(fake.statuses.at(-1)).toBe('dialog: on · PL')
})

test('a reload keeps the language', async ($, on) => {
  const fake = fakeSidecar(on)
  const { clock } = fake
  let isFirst = true
  on('state.get', { plugin: 'cc-dialog' }, (_, e, next) => {
    if (!isFirst) return next(e)
    isFirst = false
    return {
      value: {
        value: { shape: 'saved-3', value: { isOn: true, isMuted: false, lang: 'en' } },
        version: 1,
      },
    } as never
  })
  await $.session.start({ cwd: '/', surface: 'terminal', isInteractive: true })
  await clock.settle()
  expect(fake.statuses.at(-1)).toBe('dialog: on · EN')
  await $.prompt.submit({ text: 'x', asUser: false } as never)
  expect(fake.contexts.at(-1)).toEqual([note('en')])
})
