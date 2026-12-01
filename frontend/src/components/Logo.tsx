/**
 * The app's mark: its initial written as a qubit's state is, in Dirac's notation, |Q⟩, with the closing bracket in
 * tangerine. It's drawn in the colour of the name beside it, and hidden from screen readers, which read the name.
 */
export function LogoMark() {
  return (
    <svg
      className="logo-mark"
      viewBox="0 0 64 64"
      width="1em"
      height="1em"
      fill="none"
      strokeWidth={5}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      focusable="false"
    >
      <path d="M8 12v40" stroke="currentColor" />
      <circle cx="29" cy="31" r="12" stroke="currentColor" />
      <path d="M35 38l6 7" stroke="currentColor" />
      <path d="M48 12l9 20-9 20" style={{ stroke: 'var(--tangerine, #fb923c)' }} />
    </svg>
  )
}
