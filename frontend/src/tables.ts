import type { RefObject } from 'react'
import { flushSync } from 'react-dom'

/** A Markdown table to fill in: headings "Column 1", "Column 2"…, and `rows` empty rows below them. */
export function emptyTable(columns: number, rows: number): string {
  const headings = Array.from({ length: columns }, (_, i) => `Column ${i + 1}`)
  const row = (cells: string[]) => `| ${cells.join(' | ')} |`
  return [
    row(headings),
    row(headings.map((heading) => '-'.repeat(heading.length))),
    ...Array.from({ length: rows }, () => row(headings.map((heading) => ' '.repeat(heading.length)))),
  ].join('\n')
}

/** Puts an empty table below the line the cursor is in, apart from the text around it, and selects its first heading,
 * to be typed over. */
export function insertTable(
  text: string,
  setText: (text: string) => void,
  textarea: RefObject<HTMLTextAreaElement | null>,
  columns: number,
  rows: number,
) {
  const cursor = textarea.current?.selectionEnd ?? text.length
  const lineEnd = text.indexOf('\n', cursor)
  const at = lineEnd === -1 ? text.length : lineEnd
  const before = text.slice(0, at).trimEnd()
  const after = text.slice(at).replace(/^\s*\n/, '')
  const lead = before ? `${before}\n\n` : ''
  // rendered now, so that the heading is there to select
  flushSync(() => setText(`${lead}${emptyTable(columns, rows)}\n${after ? `\n${after}` : ''}`))
  const heading = lead.length + '| '.length
  textarea.current?.focus()
  textarea.current?.setSelectionRange(heading, heading + 'Column 1'.length)
}
