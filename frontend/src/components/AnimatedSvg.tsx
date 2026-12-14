import { useEffect, useRef, useState } from 'react'
import { aspectRatio } from '../animatedSvg'

type Props = {
  // the SVG's text, an image checked when it was added to be a drawing only
  svg: string
  alt: string
  // how long its animation lasts, in seconds, before it ends or starts again
  length: number
}

// what the frame of the SVG controls of it: SVG's own animation clock
type Drawing = {
  pauseAnimations: () => void
  unpauseAnimations: () => void
  animationsPaused: () => boolean
  getCurrentTime: () => number
  setCurrentTime: (seconds: number) => void
}

function seconds(time: number): string {
  return `${time.toFixed(1)} s`
}

/** An animated SVG image, with a button that plays and pauses it and a slider that moves it to any moment
 * (features/ui_images.feature). It is shown in a frame that runs nothing (sandboxed without scripts), as the same
 * page, so that its animation can be controlled; with reduced motion it starts paused. */
export function AnimatedSvg({ svg, alt, length }: Props) {
  const frame = useRef<HTMLIFrameElement>(null)
  const [drawing, setDrawing] = useState<Drawing | null>(null)
  const [playing, setPlaying] = useState(true)
  const [time, setTime] = useState(0)
  const ratio = aspectRatio(svg) ?? 4 / 3
  // the frame loads nothing besides the SVG itself: no other file, even if the SVG were to name one
  const page =
    '<!DOCTYPE html><html><head><meta http-equiv="Content-Security-Policy" ' +
    `content="default-src 'none'; style-src 'unsafe-inline'; img-src data:; font-src data:">` +
    '<style>html,body{margin:0;overflow:hidden;background:transparent}' +
    `svg{display:block;width:100%;height:auto}</style></head><body>${svg}</body></html>`

  function loaded() {
    const found = frame.current?.contentDocument?.querySelector('svg') as unknown as Drawing | null
    if (!found || typeof found.setCurrentTime !== 'function') return
    if (window.matchMedia?.('(prefers-reduced-motion: reduce)').matches) {
      found.pauseAnimations()
      setPlaying(false)
    }
    setDrawing(found)
  }

  // while it plays, the slider follows it, the animation starting again each time it ends
  useEffect(() => {
    if (!drawing || !playing) return
    let next = 0
    const follow = () => {
      setTime(drawing.getCurrentTime() % length)
      next = requestAnimationFrame(follow)
    }
    next = requestAnimationFrame(follow)
    return () => cancelAnimationFrame(next)
  }, [drawing, playing, length])

  function toggle() {
    if (!drawing) return
    if (playing) drawing.pauseAnimations()
    else drawing.unpauseAnimations()
    setPlaying(!playing)
  }

  function moveTo(to: number) {
    if (!drawing) return
    drawing.pauseAnimations()
    drawing.setCurrentTime(to)
    setPlaying(false)
    setTime(to)
  }

  return (
    <span className="animated-image" role="group" aria-label={`Animation: ${alt}`}>
      <iframe
        ref={frame}
        className="material-image"
        title={alt}
        sandbox="allow-same-origin"
        srcDoc={page}
        onLoad={loaded}
        style={{ aspectRatio: String(ratio) }}
      />
      {drawing && (
        <span className="animation-controls">
          <button type="button" className="secondary" onClick={toggle}>
            {playing ? 'Pause' : 'Play'}
          </button>
          <input
            type="range"
            min={0}
            max={length}
            step={0.1}
            value={time}
            onChange={(e) => moveTo(Number(e.target.value))}
            aria-label="Moment of the animation"
            aria-valuetext={`${seconds(time)} of ${seconds(length)}`}
          />
          <span className="note">
            {seconds(time)} / {seconds(length)}
          </span>
        </span>
      )}
    </span>
  )
}
