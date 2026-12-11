// Pure turn-taking logic of the dialog loop: no `$`, no I/O. Each function takes
// the state and returns the next state plus the actions the wiring must run.
// The sidecar answers every command exactly once, in order, so `queue` records
// why each pending `say` was sent.

export type Mode = 'off' | 'starting' | 'listening' | 'thinking' | 'speaking'
export type SayKind = 'notice' | 'answer' | 'bye'
export type State = {
  mode: Mode
  silences: number
  isNoticed: boolean
  queue: readonly SayKind[]
}
export type Act =
  | { do: 'listen' }
  | { do: 'say'; text: string }
  | { do: 'submit'; text: string }
  | { do: 'quit' }
export type Step = { state: State; acts: Act[] }

export const MAX_SILENCES = 2
export const WORK_NOTICE = 'Biorę się do pracy.'
export const GOODBYE = 'Kończę rozmowę.'
export const SILENCE_NOTICE = 'Nic nie słyszę, kończę rozmowę.'
export const NOTHING_TO_SAY = 'Gotowe.'

const STOP_PHRASES = ['koniec rozmowy', 'stop dialog', 'end dialog']

export const initial: State = {
  mode: 'off',
  silences: 0,
  isNoticed: false,
  queue: [],
}

export const normalize = (text: string) =>
  text
    .toLowerCase()
    .replace(/[^\p{L}\p{N}\s]/gu, '')
    .replace(/\s+/g, ' ')
    .trim()

export const isStopPhrase = (text: string) => STOP_PHRASES.includes(normalize(text))

const say = (s: State, kind: SayKind, text: string, mode: Mode = s.mode): Step => ({
  state: { ...s, mode, queue: [...s.queue, kind] },
  acts: [{ do: 'say', text }],
})
const listen = (s: State): Step => ({
  state: { ...s, mode: 'listening' },
  acts: [{ do: 'listen' }],
})
export const off = (): Step => ({ state: initial, acts: [{ do: 'quit' }] })

export const start = (): State => ({ ...initial, mode: 'starting' })

/** The sidecar said `ready`. */
export const ready = (s: State): Step =>
  s.mode === 'starting' ? listen(s) : { state: s, acts: [] }

/** A `heard` event: a stop phrase ends the dialog, anything else is submitted. */
export function heard(s: State, text: string): Step {
  if (s.mode !== 'listening') return { state: s, acts: [] }
  if (isStopPhrase(text)) return say(s, 'bye', GOODBYE, 'speaking')
  return {
    state: { ...s, mode: 'thinking', silences: 0, isNoticed: false },
    acts: [{ do: 'submit', text }],
  }
}

/** A `silence` event: listen again, or end the dialog after too many in a row. */
export function silence(s: State): Step {
  if (s.mode !== 'listening') return { state: s, acts: [] }
  const silences = s.silences + 1
  if (silences >= MAX_SILENCES) return say({ ...s, silences }, 'bye', SILENCE_NOTICE, 'speaking')
  return listen({ ...s, silences })
}

/** A tool call of the main conversation: say the work notice once per turn. */
export function toolCall(s: State): Step {
  if (s.mode !== 'thinking' || s.isNoticed) return { state: s, acts: [] }
  return say({ ...s, isNoticed: true }, 'notice', WORK_NOTICE)
}

/** The main conversation's turn ended: speak the answer, or leave on Esc or refusal. */
export function turnComplete(s: State, e: { reason: string; answer: string }): Step {
  if (s.mode !== 'thinking') return { state: s, acts: [] }
  if (e.reason !== 'answer') return off()
  return say(s, 'answer', e.answer.trim() || NOTHING_TO_SAY, 'speaking')
}

/** A `spoken` event; `isBusy` says a subagent or background task still runs. */
export function spoken(s: State, isBusy: boolean): Step {
  const [kind, ...queue] = s.queue
  const next = { ...s, queue }
  if (kind === 'bye') return off()
  if (kind !== 'answer') return { state: next, acts: [] }
  // Keep the microphone closed; the work's own turn will report and end here again.
  return isBusy ? { state: { ...next, mode: 'thinking' }, acts: [] } : listen(next)
}
