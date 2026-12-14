import { expect, test } from 'claude-code/testing'
import * as t from '../../hooks/turns'

const run = (chunks: string[]) => {
  let buf = t.empty
  const out: string[] = []
  for (const c of chunks) {
    const r = t.feed(buf, c)
    buf = r.buf
    out.push(...r.out)
  }
  const last = t.feed(buf, '', true)
  return [...out, ...last.out]
}

test('sentences are split across chunks and the tail is flushed at the end', () => {
  expect(run(['Cześć. Jak', ' się masz? Dobrze', '!\nTo', ' koniec'])).toEqual([
    'Cześć.',
    'Jak się masz?',
    'Dobrze!',
    'To koniec',
  ])
})

test('a full stop inside a number does not end a sentence', () => {
  expect(run(['Cena to 3.5 zł. Dalej.'])).toEqual(['Cena to 3.5 zł.', 'Dalej.'])
})

test('code blocks are dropped, even when the fence is split across chunks', () => {
  expect(run(['Oto kod: ``', '`py\nprint(1)\n`', '``\nGotowe. Koniec'])).toEqual([
    'Oto kod:',
    'Gotowe.',
    'Koniec',
  ])
  expect(run(['Tekst.\n```\nnie zamknięty. kod'])).toEqual(['Tekst.'])
})

test('an unknown language gets English notices', () => {
  expect(t.texts('xx').work).toBe('Working on it.')
  expect(t.texts('pl').work).toBe('Biorę się do pracy.')
})

test('a period before a lowercase letter or digit does not end a sentence', () => {
  for (const s of [
    'The API returns a 404, e.g. when the file is gone.',
    'Użyj narzędzi, np. git.',
    'W 2024 r. było dobrze.',
    'Spytaj dr. Kowalskiego o to.',
    'Spotkanie 12.12.2026 o 14:30.',
    'Version 3.0 is out.',
  ])
    expect(run([s])).toEqual([s])
})

test('the break after a period waits for the next character', () => {
  expect(run(['Koniec. ', 'Następne zdanie.'])).toEqual(['Koniec.', 'Następne zdanie.'])
  expect(run(['Użyj np. ', 'git. Potem', ' Koniec.'])).toEqual(['Użyj np. git.', 'Potem Koniec.'])
  expect(run(['Koniec. Następne zdanie.'])).toEqual(['Koniec.', 'Następne zdanie.'])
  expect(t.feed(t.empty, 'Koniec. ').out).toEqual([])
})
