import { useState, type FormEvent } from 'react'
import type { Deck, Section, StudyApi } from '../api'
import { DeckView } from './Assistant'
import { Icon } from './Icon'
import { ProviderChoice } from './ProviderChoice'

// as the backend has them (domain/flashcards.py)
const MIN_CARDS = 1
const MAX_CARDS = 30

type Props = {
  api: StudyApi
  courseId: string
  documentId: string
  sections: Section[]
  // the sections ticked when it opens: the one being read, or those a selection is in
  ticked: number[]
  // how a section is named, e.g. its title, or the material's filename for text before the first heading
  name: (section: Section) => string
  label: string
  onClose: () => void
}

/**
 * Flashcards of the sections the student ticks (features/ui_reviews.feature): one section is a deck of it with its
 * subsections, several a deck of them all. Asked for again, the saved deck is shown; "New deck" writes another.
 */
export function FlashcardsPanel({ api, courseId, documentId, sections, ticked, name, label, onClose }: Props) {
  const [chosen, setChosen] = useState<Set<number>>(new Set(ticked))
  const [cards, setCards] = useState(10)
  const [deck, setDeck] = useState<Deck | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)

  function toggle(position: number) {
    const next = new Set(chosen)
    if (next.has(position)) next.delete(position)
    else next.add(position)
    setChosen(next)
  }

  async function make(fresh: boolean) {
    setBusy(true)
    setError(null)
    try {
      const positions = [...chosen].sort((a, b) => a - b)
      const scope =
        positions.length === 1
          ? { course_id: courseId, document_id: documentId, section: positions[0] }
          : { course_id: courseId, document_id: documentId, sections: positions }
      setDeck(await api.flashcards(scope, cards, fresh))
    } catch (e) {
      setError((e as Error).message)
    }
    setBusy(false)
  }

  function submit(event: FormEvent) {
    event.preventDefault()
    make(false)
  }

  return (
    <aside className="assistant flashcards-panel" aria-label="Make flashcards">
      <header className="assistant-header">
        <h3>Flashcards</h3>
        <span className="note">on {label}</span>
        <button type="button" className="icon" aria-label="Close the flashcards" onClick={onClose}>
          ✕
        </button>
        <ProviderChoice api={api} />
      </header>

      <form className="deck-form" onSubmit={submit}>
        <fieldset disabled={busy}>
          <legend>Sections</legend>
          <ul className="deck-sections">
            {sections.map((section) => (
              <li key={section.position} style={{ paddingLeft: `${(section.level - 1) * 0.9}rem` }}>
                <label>
                  <input
                    type="checkbox"
                    checked={chosen.has(section.position)}
                    onChange={() => toggle(section.position)}
                  />
                  {name(section)}
                </label>
              </li>
            ))}
          </ul>
        </fieldset>
        <p className="note">A section's flashcards are of its subsections too.</p>
        <div className="deck-actions">
          <label>
            Cards
            <input
              type="number"
              min={MIN_CARDS}
              max={MAX_CARDS}
              value={cards}
              onChange={(e) => setCards(Number(e.target.value))}
              disabled={busy}
              required
            />
          </label>
          <button type="submit" disabled={busy || chosen.size === 0}>
            <Icon name="cards" />
            {busy ? 'Making…' : 'Make flashcards'}
          </button>
          {deck && (
            <button type="button" className="secondary" disabled={busy || chosen.size === 0} onClick={() => make(true)}>
              New deck
            </button>
          )}
        </div>
      </form>

      {error && (
        <p role="alert" className="error">
          {error}
        </p>
      )}
      {deck && <DeckView deck={deck} />}
    </aside>
  )
}
