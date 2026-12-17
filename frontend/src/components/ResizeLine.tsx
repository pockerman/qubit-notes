import { useRef, type KeyboardEvent, type PointerEvent, type RefObject } from 'react'
import { keepWidth, MIN_PANEL, MIN_TEXT } from '../panelWidth'

// how far an arrow key moves the line, in pixels
const STEP = 32

type Props = {
  // the panel beside the text, and the text
  panel: RefObject<HTMLElement | null>
  text: RefObject<HTMLElement | null>
  onWidth: (width: number | null) => void
}

/**
 * The line between the text and the panel beside it (features/ui_study.feature): dragged, or moved with the arrow
 * keys, it gives the panel more or less of the page; a double click gives it its own width back.
 */
export function ResizeLine({ panel, text, onWidth }: Props) {
  const drag = useRef<{ x: number; width: number } | null>(null)

  function widthOf(width: number): number {
    const box = panel.current?.getBoundingClientRect()
    const from = text.current?.getBoundingClientRect().left
    // the text keeps at least its least, with the gap between them
    const most = box && from !== undefined ? box.right - from - MIN_TEXT - 20 : width
    return Math.round(Math.max(MIN_PANEL, Math.min(width, most)))
  }

  function current(): number {
    return panel.current?.getBoundingClientRect().width ?? MIN_PANEL
  }

  function start(event: PointerEvent<HTMLDivElement>) {
    event.preventDefault()
    event.currentTarget.setPointerCapture(event.pointerId)
    event.currentTarget.classList.add('dragging')
    drag.current = { x: event.clientX, width: current() }
  }

  function move(event: PointerEvent<HTMLDivElement>) {
    if (!drag.current) return
    // the line is the panel's left edge: to the left widens it
    onWidth(widthOf(drag.current.width + drag.current.x - event.clientX))
  }

  function end(event: PointerEvent<HTMLDivElement>) {
    if (!drag.current) return
    drag.current = null
    event.currentTarget.classList.remove('dragging')
    keepWidth(current())
  }

  function key(event: KeyboardEvent<HTMLDivElement>) {
    const by = event.key === 'ArrowLeft' ? STEP : event.key === 'ArrowRight' ? -STEP : 0
    if (!by) return
    event.preventDefault()
    const width = widthOf(current() + by)
    onWidth(width)
    keepWidth(width)
  }

  return (
    <div
      className="resize-line"
      role="separator"
      aria-orientation="vertical"
      aria-label="Resize the panel beside the text"
      aria-valuenow={Math.round(current())}
      aria-valuemin={MIN_PANEL}
      tabIndex={0}
      title="Drag to resize; double-click for its own width"
      onPointerDown={start}
      onPointerMove={move}
      onPointerUp={end}
      onPointerCancel={end}
      onKeyDown={key}
      onDoubleClick={() => {
        onWidth(null)
        keepWidth(null)
      }}
    />
  )
}

/**
 * The same line between the material being edited or written and the tool beside it, the writing assistant or a
 * code editor (features/ui_writing_assistant.feature): the text is the box's form, the panel its aside.
 */
export function EditResizeLine({ box, onWidth }: { box: RefObject<HTMLElement | null>; onWidth: Props['onWidth'] }) {
  const text = {
    get current() {
      return box.current?.querySelector<HTMLElement>(':scope > form') ?? null
    },
  }
  const panel = {
    get current() {
      return box.current?.querySelector<HTMLElement>(':scope > aside') ?? null
    },
  }
  return <ResizeLine panel={panel} text={text} onWidth={onWidth} />
}
