import { href } from '../router'
import { Icon } from './Icon'

/** "My courses" and "My papers", one tab each, above both: a student lands on their courses. */
export function LibraryTabs({ current }: { current: 'courses' | 'papers' }) {
  return (
    <nav className="library-tabs" aria-label="My library">
      <a href={href({ page: 'courses' })} aria-current={current === 'courses' ? 'page' : undefined}>
        <Icon name="book" />
        My courses
      </a>
      <a href={href({ page: 'papers' })} aria-current={current === 'papers' ? 'page' : undefined}>
        <Icon name="paper" />
        My papers
      </a>
    </nav>
  )
}
