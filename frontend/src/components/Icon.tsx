/**
 * The app's icons, drawn in the colour of the text beside them, so they suit any button and either theme. An icon
 * only goes with a label, never instead of one: it is hidden from screen readers, and a button's name stays its
 * words.
 */

// each icon's strokes, on a 24 × 24 grid
const PATHS = {
  add: ['M12 5v14', 'M5 12h14'],
  upload: ['M12 15V4', 'M7 9l5-5 5 5', 'M5 20h14'],
  download: ['M12 4v11', 'M7 10l5 5 5-5', 'M5 20h14'],
  edit: ['M4 20h4L19 9l-4-4L4 16z', 'M13.5 6.5l4 4'],
  delete: ['M4 7h16', 'M9 7V4h6v3', 'M6 7l1 13h10l1-13', 'M10 11v5', 'M14 11v5'],
  members: [
    'M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7z',
    'M2.5 20c0-3.3 2.9-5.5 6.5-5.5s6.5 2.2 6.5 5.5',
    'M16 4.3a3.5 3.5 0 0 1 0 6.4',
    'M17.5 14.7c2.4.6 4 2.5 4 5.3',
  ],
  repository: [
    'M6 8a2 2 0 1 0 0-4 2 2 0 0 0 0 4z',
    'M6 20a2 2 0 1 0 0-4 2 2 0 0 0 0 4z',
    'M18 10a2 2 0 1 0 0-4 2 2 0 0 0 0 4z',
    'M6 8v8',
    'M18 10c0 3.5-3 5-8 6',
  ],
  code: ['M8 7l-5 5 5 5', 'M16 7l5 5-5 5', 'M14 4l-4 16'],
  book: ['M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5z', 'M4 20.5V5.5', 'M8 7h8'],
  paper: ['M14 3H6v18h12V7z', 'M14 3v4h4', 'M9 12h6', 'M9 16h6'],
  cards: ['M4 8h12v12H4z', 'M8 4h12v12'],
  settings: [
    'M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6z',
    'M12 2v3',
    'M12 19v3',
    'M2 12h3',
    'M19 12h3',
    'M4.9 4.9L7 7',
    'M17 17l2.1 2.1',
    'M4.9 19.1L7 17',
    'M17 7l2.1-2.1',
  ],
  ai: ['M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z', 'M19 15.5l.7 1.8 1.8.7-1.8.7-.7 1.8-.7-1.8-1.8-.7 1.8-.7z'],
  account: ['M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8z', 'M4 21c0-4 3.6-6.5 8-6.5s8 2.5 8 6.5'],
  usage: ['M4 4v16h16', 'M8 16v-5', 'M12 16V8', 'M16 16v-3'],
  signOut: ['M9 4H5v16h4', 'M14 8l4 4-4 4', 'M18 12H9'],
  check: ['M5 12.5l4.5 4.5L19 7'],
  understanding: ['M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z', 'M8 12.5l2.8 2.8L16 9.5'],
  audio: ['M4 15v-3a8 8 0 0 1 16 0v3', 'M4 15h3v5H4z', 'M17 15h3v5h-3z'],
  highlight: ['M14.5 4.5l5 5-8 8h-5v-5z', 'M4 21h7'],
  note: ['M5 4h14v11l-5 5H5z', 'M14 20v-5h5'],
  copy: ['M9 9h11v11H9z', 'M5 15H4V4h11v1'],
  newSubject: ['M3 7.5A2 2 0 0 1 5 5.5h4l2 2h8a2 2 0 0 1 2 2V18a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z', 'M12 11v6', 'M9 14h6'],
  newTopic: ['M4 6h12', 'M4 12h8', 'M4 18h8', 'M17 13v8', 'M13 17h8'],
  push: ['M7 18a4 4 0 0 1-.6-8A6 6 0 0 1 17.8 9 4 4 0 0 1 17 18', 'M12 12v8', 'M9 15l3-3 3 3'],
  connect: [
    'M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1',
    'M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1',
  ],
  disconnect: ['M9 15l-1.5 1.5a3 3 0 0 1-4-4L5 11', 'M15 9l1.5-1.5a3 3 0 0 1 4 4L19 13', 'M4 4l16 16'],
  menu: ['M4 6h16', 'M4 12h16', 'M4 18h16'],
  ask: ['M4 5h16v11H9l-5 4z', 'M9 10.5h6'],
  write: ['M12 20h8', 'M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z'],
  lessons: ['M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5z', 'M4 20.5V5.5', 'M12 7v6', 'M9 10h6'],
  rename: ['M4 7V5h16v2', 'M12 5v14', 'M9 19h6'],
  image: ['M4 5h16v14H4z', 'M4 16l5-5 4 4 2-2 5 5', 'M15.5 9.5h.01'],
} as const

export type IconName = keyof typeof PATHS

export function Icon({ name }: { name: IconName }) {
  return (
    <svg
      className="icon-svg"
      viewBox="0 0 24 24"
      width="1em"
      height="1em"
      fill="none"
      stroke="currentColor"
      strokeWidth={2}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      focusable="false"
    >
      {PATHS[name].map((d) => (
        <path key={d} d={d} />
      ))}
    </svg>
  )
}
