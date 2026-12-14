// Pure helpers of read-aloud: spoken notices and the sentence splitter. No `$`, no I/O.

const TEXTS = {
  pl: { work: 'Biorę się do pracy.', permission: 'Potrzebuję Twojej zgody na klawiaturze.' },
  en: { work: 'Working on it.', permission: 'I need your approval on the keyboard.' },
}
/** The spoken notices of a language; an unknown one gets English. */
export const texts = (lang: string) => TEXTS[lang as keyof typeof TEXTS] ?? TEXTS.en

export type Buf = { text: string; isCode: boolean }
export const empty: Buf = { text: '', isCode: false }

const FENCE = '```'
// A period ends a sentence only before an uppercase letter or a quote/bracket, so "e.g. x", "r. było", "3.0 is" stay whole.
const END =
  /[!?]+(?=\s)|(?<!\b(?:[Dd]r|[Mm]r|[Mm]rs|[Pp]rof|[Mm]gr|[Ii]nż|[Uu]l|[Ss]w))\.+(?=\s+[^\s\p{Ll}\d])|\n/u

/**
 * Add streamed text; returns the complete sentences found and the rest. A sentence ends with
 * ! ? before whitespace, a period before whitespace and an uppercase letter (the last candidate waits
 * for that letter), or a newline. Fenced code blocks are dropped, never half sent.
 * `isFinal` flushes the rest (an unclosed code block is dropped).
 */
export function feed(b: Buf, chunk: string, isFinal = false): { buf: Buf; out: string[] } {
  let { text, isCode } = b
  text += chunk
  const out: string[] = []
  const push = (s: string) => s.trim() && out.push(s.trim())
  for (;;) {
    const fence = text.indexOf(FENCE)
    if (isCode) {
      if (fence < 0) break
      text = text.slice(fence + FENCE.length)
      isCode = false
      continue
    }
    const head = fence < 0 ? text : text.slice(0, fence)
    const m = END.exec(head)
    if (m) {
      push(text.slice(0, m.index + m[0].length))
      text = text.slice(m.index + m[0].length)
    } else if (fence >= 0) {
      push(head)
      text = text.slice(fence + FENCE.length)
      isCode = true
    } else break
  }
  if (isFinal) {
    if (!isCode) push(text)
    return { buf: empty, out }
  }
  return { buf: { text, isCode }, out }
}
