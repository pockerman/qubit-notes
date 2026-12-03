/** The width of the panel beside the text, as the student chose it by moving the line between them. */

// the panel beside the text is at least this wide, and leaves the text at least this, in pixels
export const MIN_PANEL = 280
export const MIN_TEXT = 320
// where the width chosen is kept, in the browser
const KEPT = 'qubit-notes:panel-width'

/** the width of the panel beside the text the student chose, if they did */
export function keptWidth(): number | null {
  const kept = Number(localStorage.getItem(KEPT))
  return Number.isFinite(kept) && kept >= MIN_PANEL ? kept : null
}

/** keeps the width chosen, or forgets it (null), so the panel is as wide as it is by default */
export function keepWidth(width: number | null) {
  if (width === null) localStorage.removeItem(KEPT)
  else localStorage.setItem(KEPT, String(Math.round(width)))
}
