import { useEffect, useRef, useState, type FormEvent } from 'react'
import type { Attempt, Deck, Doing, OutOfDate, Progress, Quiz, Rating, Scope, Source, StudyApi, Turn } from '../api'
import { href } from '../router'
import { Markdown } from './Markdown'
import { ProviderChoice } from './ProviderChoice'
import { Thumbs } from './Thumbs'
import { Icon } from './Icon'

type Props = {
  api: StudyApi
  // where the student is: a section of a material, or a topic
  where: Scope
  // what the conversation is on, e.g. the material's filename or the topic
  label: string
  onClose: () => void
}

function Cited({ sources }: { sources: Source[] }) {
  if (sources.length === 0) return null
  return (
    <details className="cited">
      <summary>From {sources.length === 1 ? '1 section' : `${sources.length} sections`}</summary>
      <ul>
        {sources.map((source) => (
          <li key={`${source.document_id}-${source.section}`}>
            {source.filename} › {source.title}
          </li>
        ))}
      </ul>
    </details>
  )
}

function Stale({ outOfDate }: { outOfDate: OutOfDate | null }) {
  if (!outOfDate) return null
  const changes = [
    outOfDate.added.length ? `${outOfDate.added.join(', ')} added` : '',
    outOfDate.removed.length ? `${outOfDate.removed.join(', ')} removed` : '',
    outOfDate.edited?.length ? `${outOfDate.edited.join(', ')} edited` : '',
  ].filter(Boolean)
  return (
    <p role="status" className="warning">
      Out of date: {changes.join('; ')} since it was written.
    </p>
  )
}

/** A quiz to take, with the student's scores on it. */
function QuizView({ api, quiz }: { api: StudyApi; quiz: Quiz }) {
  const [answers, setAnswers] = useState<(number | null)[]>(() => quiz.questions.map(() => null))
  const [attempt, setAttempt] = useState<Attempt | null>(null)
  const [scores, setScores] = useState<Attempt[]>([])
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    api.attempts(quiz.id).then(setScores, () => undefined)
  }, [api, quiz.id])

  async function submit(event: FormEvent) {
    event.preventDefault()
    try {
      setAttempt(await api.takeQuiz(quiz.id, answers))
      setScores(await api.attempts(quiz.id))
    } catch (e) {
      setError((e as Error).message)
    }
  }

  return (
    <section className="study-card" aria-label="Quiz">
      {error && (
        <p role="alert" className="error">
          {error}
        </p>
      )}
      <Stale outOfDate={quiz.out_of_date} />
      <form aria-label="Questions" onSubmit={submit}>
        <ol className="questions">
          {quiz.questions.map((question, i) => {
            const result = attempt?.results[i]
            return (
              <li key={i} className={result ? (result.correct ? 'right' : 'wrong') : undefined}>
                <fieldset disabled={Boolean(attempt)}>
                  <legend>{question.question}</legend>
                  {question.choices.map((choice, j) => (
                    <label key={j} className={result && j === result.correct_choice ? 'choice correct' : 'choice'}>
                      <input
                        type="radio"
                        name={`${quiz.id}-question-${i}`}
                        checked={answers[i] === j}
                        onChange={() => setAnswers(answers.map((a, k) => (k === i ? j : a)))}
                      />
                      {choice}
                    </label>
                  ))}
                </fieldset>
                {result && !result.correct && (
                  <p className="note">
                    The answer is “{question.choices[result.correct_choice]}”. Study again: {result.source.filename}{' '}
                    › {result.source.title}
                  </p>
                )}
              </li>
            )
          })}
        </ol>
        {attempt ? (
          <div className="actions">
            <p role="status" className="score">
              You scored {attempt.score} out of {attempt.total}
            </p>
            <button
              type="button"
              className="secondary"
              onClick={() => {
                setAnswers(quiz.questions.map(() => null))
                setAttempt(null)
              }}
            >
              Take it again
            </button>
          </div>
        ) : (
          <button type="submit">Check my answers</button>
        )}
      </form>
      {scores.length > 0 && (
        <details>
          <summary>My scores ({scores.length})</summary>
          <ul aria-label="My scores">
            {scores.map((s) => (
              <li key={s.id}>
                {s.score} of {s.total} · {new Date(s.created_at).toLocaleString()}
              </li>
            ))}
          </ul>
        </details>
      )}
    </section>
  )
}

/** A deck of flashcards, each turned over to see its back; they are reviewed on the Reviews page. */
export function DeckView({ deck }: { deck: Deck }) {
  const [turned, setTurned] = useState<Set<string>>(() => new Set())

  function turn(id: string) {
    const next = new Set(turned)
    if (!next.delete(id)) next.add(id)
    setTurned(next)
  }

  return (
    <section className="study-card" aria-label="Flashcards">
      <Stale outOfDate={deck.out_of_date} />
      <ol className="flashcards">
        {deck.cards.map((card, i) => (
          <li key={card.id} aria-label={`Card ${i + 1}`}>
            <Markdown text={card.front} />
            {turned.has(card.id) && (
              <div className="back" aria-label="Its answer">
                <Markdown text={card.back} />
              </div>
            )}
            <button type="button" className="secondary" aria-expanded={turned.has(card.id)} onClick={() => turn(card.id)}>
              {turned.has(card.id) ? 'Hide the answer' : 'Show the answer'}
            </button>
          </li>
        ))}
      </ol>
      <Cited sources={deck.sources} />
      <p className="note">
        They come back for review when you are about to forget them: <a href={href({ page: 'reviews' })}>Reviews</a>
      </p>
    </section>
  )
}

function Reply({ api, turn }: { api: StudyApi; turn: Turn }) {
  if (turn.kind === 'summary') {
    if (!turn.summary) return <p className="note">This summary was deleted with its material.</p>
    return (
      <section className="study-card" aria-label="Summary">
        <Stale outOfDate={turn.summary.out_of_date} />
        <Markdown text={turn.summary.content} />
        <Cited sources={turn.summary.sources} />
      </section>
    )
  }
  if (turn.kind === 'quiz') {
    if (!turn.quiz) return <p className="note">This quiz was deleted with its material.</p>
    return <QuizView api={api} quiz={turn.quiz} />
  }
  if (turn.kind === 'flashcards') {
    if (!turn.deck) return <p className="note">These flashcards were deleted with their material.</p>
    return <DeckView deck={turn.deck} />
  }
  return (
    <section aria-label="Answer" className={turn.covered && turn.kind !== 'declined' ? undefined : 'not-covered'}>
      <Markdown text={turn.answer} />
      <Cited sources={turn.sources} />
    </section>
  )
}

/** a reply as Markdown, to copy: a quiz with its questions and choices, flashcards with their fronts and backs */
function asMarkdown(turn: Turn): string {
  if (turn.kind === 'summary' && turn.summary) return turn.summary.content
  if (turn.kind === 'quiz' && turn.quiz) {
    return turn.quiz.questions
      .map((q, i) => [`${i + 1}. ${q.question}`, ...q.choices.map((choice) => `   - ${choice}`)].join('\n'))
      .join('\n\n')
  }
  if (turn.kind === 'flashcards' && turn.deck) {
    return turn.deck.cards.map((card) => `**${card.front}**\n\n${card.back}`).join('\n\n---\n\n')
  }
  return turn.answer
}

/** Below a reply: copying it, and rating it with a thumb, which chosen again takes the rating back. */
function ReplyActions({ api, turn, onRated }: { api: StudyApi; turn: Turn; onRated: (turn: Turn) => void }) {
  const [copied, setCopied] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!copied) return
    const done = setTimeout(() => setCopied(false), 2000)
    return () => clearTimeout(done)
  }, [copied])

  async function copy() {
    setError(null)
    try {
      await navigator.clipboard.writeText(asMarkdown(turn))
      setCopied(true)
    } catch {
      setError("Couldn't copy it; select the text and copy it instead.")
    }
  }

  async function rate(rating: Rating | null) {
    setError(null)
    try {
      onRated(await api.rate(turn.id, rating))
    } catch (e) {
      setError((e as Error).message)
    }
  }

  return (
    <div className="reply-actions" role="group" aria-label="Reply actions">
      <button type="button" className="icon" onClick={copy} title="Copy as Markdown">
        {copied ? '✓ Copied' : 'Copy'}
      </button>
      <Thumbs rating={turn.rating} onRate={rate} />
      {error && (
        <span role="alert" className="error">
          {error}
        </span>
      )}
    </div>
  )
}

// what the student is told the assistant is doing while they wait for its reply
const DOING: Record<Doing, string> = {
  thinking: 'Thinking',
  searching: 'Searching your material',
  writing: 'Writing',
  summary: 'Writing a summary',
  quiz: 'Writing a quiz',
  flashcards: 'Making flashcards',
}

/** What the assistant is doing, with dots that move, so it is seen to be at work. */
function Working({ doing }: { doing: Doing }) {
  return (
    <p role="status" className="note working">
      {DOING[doing]}
      <span className="dots" aria-hidden="true">
        <span>.</span>
        <span>.</span>
        <span>.</span>
      </span>
    </p>
  )
}

/** The reply being made: an answer's text so far, as it is written, and what the assistant is doing. */
type Replying = { doing: Doing; text: string }

function replied(replying: Replying, progress: Progress): Replying {
  if (progress.type === 'status') return { ...replying, doing: progress.status }
  if (progress.type === 'restart') return { ...replying, text: '' }
  return { ...replying, text: replying.text + progress.text }
}

/** The assistant: the student asks in their own words, for answers, summaries and quizzes, and on a topic flashcards. */
export function Assistant({ api, where, label, onClose }: Props) {
  const [turns, setTurns] = useState<Turn[] | null>(null)
  const [question, setQuestion] = useState('')
  const [asking, setAsking] = useState<string | null>(null)
  const [replying, setReplying] = useState<Replying>({ doing: 'thinking', text: '' })
  const [error, setError] = useState<string | null>(null)
  // the conversation scrolls on its own: to its end when it opens; to the question being answered while its reply is
  // written, its end followed until the question is at the top, so a long reply is read from the start, unless the
  // student scrolls themselves; and to the question just answered once its reply comes; else it stays put
  const list = useRef<HTMLOListElement>(null)
  const answered = useRef<HTMLLIElement>(null)
  const pending = useRef<HTMLLIElement>(null)
  const showAnswered = useRef(false)
  const showEnd = useRef(false)
  const following = useRef(true)
  // the conversation is on the material or the topic, whichever section is being read
  const about: Scope = where.document_id
    ? { course_id: where.course_id, document_id: where.document_id }
    : { course_id: where.course_id, subject: where.subject, topic: where.topic }
  const aboutKey = JSON.stringify(about)

  useEffect(() => {
    api.conversation(JSON.parse(aboutKey)).then(
      (conversation) => {
        showEnd.current = true
        setTurns(conversation.turns)
      },
      (e: Error) => setError(e.message),
    )
  }, [api, aboutKey])

  useEffect(() => {
    const box = list.current
    if (!box) return
    if (showAnswered.current && answered.current) {
      showAnswered.current = false
      if (following.current) {
        box.scrollTop += answered.current.getBoundingClientRect().top - box.getBoundingClientRect().top
      }
    } else if (asking && pending.current) {
      if (following.current) {
        box.scrollTop += pending.current.getBoundingClientRect().top - box.getBoundingClientRect().top
      }
    } else if (showEnd.current) {
      showEnd.current = false
      box.scrollTop = box.scrollHeight
    }
  }, [turns, asking, replying])

  async function ask(event: FormEvent) {
    event.preventDefault()
    const text = question.trim()
    if (!text) return
    setError(null)
    setAsking(text)
    setReplying({ doing: 'thinking', text: '' })
    following.current = true
    setQuestion('')
    try {
      const turn = await api.askStreamed(where, text, (progress) => setReplying((r) => replied(r, progress)))
      showAnswered.current = true
      setTurns((earlier) => [...(earlier ?? []), turn])
    } catch (e) {
      setError((e as Error).message)
      setQuestion(text)
    } finally {
      setAsking(null)
    }
  }

  async function startAgain() {
    try {
      await api.startAgain(about)
      setTurns([])
    } catch (e) {
      setError((e as Error).message)
    }
  }

  return (
    <aside className="assistant" aria-label="Assistant">
      <header className="assistant-header">
        <h3>Assistant</h3>
        <span className="note">on {label}</span>
        <button type="button" className="secondary" onClick={startAgain} disabled={!turns?.length || asking !== null}>
          New conversation
        </button>
        <button type="button" className="icon" aria-label="Close the assistant" onClick={onClose}>
          ✕
        </button>
        <ProviderChoice api={api} />
      </header>

      <ol
        className="turns"
        aria-label="Conversation"
        ref={list}
        // the student scrolling themselves while a reply is written: it is left where they put it
        onWheel={() => (following.current = false)}
        onTouchMove={() => (following.current = false)}
      >
        {turns?.length === 0 && !asking && (
          <li className="note">
            {where.document_id
              ? 'Ask about your material, or ask for a summary or a quiz, e.g. “Summarise this section” or “Quiz me ' +
                'with 5 questions on the whole document”. Flashcards are made with the Flashcards button.'
              : 'Ask about your material, or ask for a summary, a quiz or flashcards, e.g. “Summarise this topic”, ' +
                '“Quiz me with 5 questions” or “Make flashcards of this topic”.'}
          </li>
        )}
        {turns?.map((turn, i) => (
          <li key={turn.id} className="turn" ref={i === turns.length - 1 ? answered : undefined}>
            <p className="asked">{turn.question}</p>
            <Reply api={api} turn={turn} />
            <ReplyActions
              api={api}
              turn={turn}
              onRated={(rated) =>
                setTurns((all) => all?.map((t) => (t.id === rated.id ? { ...t, rating: rated.rating } : t)) ?? null)
              }
            />
          </li>
        ))}
        {asking && (
          <li className="turn" ref={pending} aria-busy="true">
            <p className="asked">{asking}</p>
            {replying.text && (
              <section aria-label="Answer so far">
                <Markdown text={replying.text} />
              </section>
            )}
            <Working doing={replying.doing} />
          </li>
        )}
      </ol>

      {error && (
        <p role="alert" className="error">
          {error}
        </p>
      )}
      <form className="ask" aria-label="Ask the assistant" onSubmit={ask}>
        <label>
          Ask the assistant
          <textarea
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault()
                e.currentTarget.form?.requestSubmit()
              }
            }}
            rows={2}
            disabled={asking !== null}
          />
        </label>
        <button type="submit" disabled={asking !== null || !question.trim()}>
          <Icon name="ask" />
          Ask
        </button>
      </form>
    </aside>
  )
}
