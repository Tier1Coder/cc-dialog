import { expect, test } from 'claude-code/testing'
import * as t from '../../hooks/turns'

const listening = { ...t.initial, mode: 'listening' } as const
const thinking = { ...t.initial, mode: 'thinking' } as const

test('stop phrases ignore case and punctuation', () => {
  for (const phrase of ['Koniec rozmowy.', ' STOP   dialog!', 'End, dialog']) {
    const { state, acts } = t.heard(listening, phrase)
    expect(acts).toEqual([{ do: 'say', text: t.GOODBYE }])
    expect(t.spoken(state, false).state.mode).toBe('off')
  }
  expect(t.isStopPhrase('koniec rozmowy proszę')).toBe(false)
})

test('other speech is submitted and moves to thinking', () => {
  const { state, acts } = t.heard({ ...listening, silences: 1 }, 'ile to dwa plus dwa?')
  expect(acts).toEqual([{ do: 'submit', text: 'ile to dwa plus dwa?' }])
  expect(state).toMatchObject({ mode: 'thinking', silences: 0 })
})

test('two silences in a row end the dialog, a heard text resets the count', () => {
  const one = t.silence(listening)
  expect(one.acts).toEqual([{ do: 'listen' }])
  const two = t.silence(one.state)
  expect(two.acts).toEqual([{ do: 'say', text: t.SILENCE_NOTICE }])
  expect(t.spoken(two.state, false).acts).toEqual([{ do: 'quit' }])
  const reset = t.heard(one.state, 'cześć').state
  expect(t.silence({ ...reset, mode: 'listening' }).acts).toEqual([{ do: 'listen' }])
})

test('the work notice is said once per turn, then again in the next', () => {
  const first = t.toolCall(thinking)
  expect(first.acts).toEqual([{ do: 'say', text: t.WORK_NOTICE }])
  expect(t.toolCall(first.state).acts).toEqual([])
  const next = t.heard({ ...first.state, mode: 'listening' }, 'dalej')
  expect(t.toolCall(next.state).acts).toHaveLength(1)
  expect(t.toolCall(listening).acts).toEqual([])
})

test('an answer is spoken, then listening resumes unless work is still running', () => {
  const done = t.turnComplete(thinking, { reason: 'answer', answer: 'Cztery.' })
  expect(done.acts).toEqual([{ do: 'say', text: 'Cztery.' }])
  expect(t.spoken(done.state, false).acts).toEqual([{ do: 'listen' }])
  const busy = t.spoken(done.state, true)
  expect(busy.acts).toEqual([])
  expect(busy.state.mode).toBe('thinking')
})

test('the notice spoken before the answer does not open the microphone', () => {
  const noticed = t.toolCall(thinking).state
  const done = t.turnComplete(noticed, {
    reason: 'answer',
    answer: 'Gotowe.',
  }).state
  const afterNotice = t.spoken(done, false)
  expect(afterNotice.acts).toEqual([])
  expect(t.spoken(afterNotice.state, false).acts).toEqual([{ do: 'listen' }])
})

test('a refused or interrupted turn turns the dialog off', () => {
  for (const reason of ['aborted', 'refusal', 'error']) {
    const { state, acts } = t.turnComplete(thinking, { reason, answer: '' })
    expect(acts).toEqual([{ do: 'quit' }])
    expect(state.mode).toBe('off')
  }
})
