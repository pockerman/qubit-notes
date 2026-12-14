// An SVG image animated with SVG's own animation elements (SMIL), which the reader can pause and move through
// (features/ui_images.feature). Animations made with CSS can't be moved through, so they aren't counted.

const ANIMATIONS = 'animate, animateTransform, animateMotion, animateColor, set'

/** seconds of an SMIL clock value, e.g. "26s", "500ms", "1.5", "0:26" or "1:02:03.5"; null if it's none */
export function clockSeconds(value: string | null): number | null {
  const text = (value ?? '').trim()
  const timed = /^(\d+(?:\.\d+)?)(h|min|s|ms)?$/.exec(text)
  if (timed) {
    const unit = { h: 3600, min: 60, s: 1, ms: 0.001 }[timed[2] ?? 's'] ?? 1
    return Number(timed[1]) * unit
  }
  const clock = /^(?:(\d+):)?(\d{1,2}):(\d{2}(?:\.\d+)?)$/.exec(text)
  if (clock) return Number(clock[1] ?? 0) * 3600 + Number(clock[2]) * 60 + Number(clock[3])
  return null
}

/** How long the SVG's animation lasts, in seconds, before it ends or starts again: the latest end of its animations
 * that have a duration; null if it has none, so it's an image like any other. */
export function animationLength(svg: string): number | null {
  const parsed = new DOMParser().parseFromString(svg, 'image/svg+xml')
  if (parsed.querySelector('parsererror')) return null
  let length = 0
  for (const animation of parsed.querySelectorAll(ANIMATIONS)) {
    const duration = clockSeconds(animation.getAttribute('dur'))
    if (duration === null || duration <= 0) continue
    // a begin that is a time; one that waits for an event or another animation is taken as 0
    const begin = clockSeconds(animation.getAttribute('begin')) ?? 0
    length = Math.max(length, begin + duration)
  }
  return length > 0 ? length : null
}

/** The SVG's width over its height, from its viewBox, else its width and height; null if it gives neither. */
export function aspectRatio(svg: string): number | null {
  const root = new DOMParser().parseFromString(svg, 'image/svg+xml').documentElement
  const box = (root.getAttribute('viewBox') ?? '').trim().split(/[\s,]+/).map(Number)
  if (box.length === 4 && box[2] > 0 && box[3] > 0) return box[2] / box[3]
  const width = parseFloat(root.getAttribute('width') ?? '')
  const height = parseFloat(root.getAttribute('height') ?? '')
  return width > 0 && height > 0 ? width / height : null
}
