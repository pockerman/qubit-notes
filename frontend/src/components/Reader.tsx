import { useCallback, useEffect, useRef, useState, type CSSProperties, type FormEvent } from 'react'
import {
  waitForUpload,
  type MaterialImages,
  type Neighbours,
  type NewNote,
  type Note,
  type OpenedMaterial,
  type Reference,
  type SectionText,
  type StudyApi,
  type Topic,
} from '../api'
import { useImageDrafts } from '../imageDrafts'
import { formatMoment } from '../moments'
import { namesOf } from '../names'
import { brokenReferences } from '../notices'
import { insertAtCursor, referenceLinks } from '../referenceLinks'
import { insertTable } from '../tables'
import { href } from '../router'
import { AddImage } from './AddImage'
import { AddReference } from './AddReference'
import { AddTable } from './AddTable'
import { Assistant } from './Assistant'
import { AudioPanel } from './AudioPanel'
import { ComprehensionPanel } from './ComprehensionPanel'
import { FlashcardsPanel } from './FlashcardsPanel'
import { ProgramEditor } from './ProgramEditor'
import { useProgramEditors } from '../programs'
import { useSubjectTools } from '../subjectTools'
import { ToolsMenu } from './ToolsMenu'
import { EditResizeLine, ResizeLine } from './ResizeLine'
import { keptWidth } from '../panelWidth'
import { WritingAssistant } from './WritingAssistant'
import { Markdown, type ImageRenderer } from './Markdown'
import { MaterialImage } from './MaterialImage'
import { NotesPanel } from './NotesPanel'
import { Icon } from './Icon'

type Props = {
  api: StudyApi
  courseId: string
  documentId: string
  // the position of the section to open it at; its first if not given
  section?: number
  // whether the student may edit the material: they own the course
  canEdit: boolean
  // back to the material's topic, once it's known which
  onClose: (material: OpenedMaterial | null) => void
  // a paper, shown by its title in its collection, read on its own rather than in an order of material
  paper?: { title: string; collection: string }
}

// the material whose text can be edited
const EDITABLE = ['text/plain', 'text/markdown']

/** Shows a material's images where its Markdown refers to them; images on the web as they are. */
function materialImages(
  api: StudyApi,
  courseId: string,
  documentId: string,
  images: MaterialImages | null,
  onAdd?: (images: MaterialImages) => void,
): ImageRenderer {
  return (src, alt, key) =>
    /^https:/i.test(src) ? (
      <img key={key} className="material-image" src={src} alt={alt} loading="lazy" referrerPolicy="no-referrer" />
    ) : images === null ? (
      <span key={key} className="note">
        Loading image…
      </span>
    ) : (
      <MaterialImage
        key={`${key}:${src}`}
        api={api}
        courseId={courseId}
        documentId={documentId}
        path={src}
        alt={alt}
        missing={!images.images.includes(src)}
        onAdd={onAdd}
      />
    )
}

type EditorProps = {
  api: StudyApi
  courseId: string
  documentId: string
  // Markdown material can have images added as it's edited
  markdown: boolean
  // told of the references of the saved text that are broken, as written
  onSaved: (brokenReferences: string[]) => void
  onCancel: () => void
  // the topic it is in, and whether the writing assistant is open beside it
  subject: string
  topic: string
  writing: boolean
  onWriting: (open: boolean) => void
}

/** Edits the text of a Markdown or text material; once saved, it's processed again. */
function Editor({
  api,
  courseId,
  documentId,
  markdown,
  onSaved,
  onCancel,
  subject,
  topic,
  writing,
  onWriting,
}: EditorProps) {
  const [text, setText] = useState<string | null>(null)
  const [saving, setSaving] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const textarea = useRef<HTMLTextAreaElement>(null)
  const images = useImageDrafts({
    text: text ?? '',
    setText,
    textarea,
    setError,
  })

  useEffect(() => {
    api.materialText(courseId, documentId).then(setText, (e: Error) => setError(e.message))
  }, [api, courseId, documentId])

  async function save(event: FormEvent) {
    event.preventDefault()
    if (text === null) return
    setError(null)
    try {
      setSaving('Saving…')
      const upload = await api.editMaterial(courseId, documentId, text)
      setSaving('Processing your changes…')
      const job = await waitForUpload(api, upload.job_id)
      if (job.status === 'failed') throw new Error(`Processing failed: ${job.error}`)
      const failed = await images.keepWith(api, upload.course_id, upload.document_id, text)
      if (failed.length) throw new Error(`Your changes were saved, but not all the images: ${failed.join('; ')}`)
      onSaved(upload.broken_references)
    } catch (e) {
      setError((e as Error).message)
      setSaving(null)
    }
  }

  return (
    <>
      <form className="editor" aria-label="Edit material" onSubmit={save}>
        {error && (
          <p role="alert" className="error">
            {error}
          </p>
        )}
        {text === null ? (
          <p className="note">Opening…</p>
        ) : (
          <label>
            Text
            <textarea
              ref={textarea}
              value={text}
              onChange={(e) => setText(e.target.value)}
              onPaste={markdown ? (e) => images.pasteOrDrop(e.clipboardData?.files, e) : undefined}
              onDrop={markdown ? (e) => images.pasteOrDrop(e.dataTransfer?.files, e) : undefined}
              rows={24}
              spellCheck
            />
          </label>
        )}
        {markdown && text !== null && <AddImage onInsert={images.insert} />}
        {markdown && text !== null && (
          <AddTable onInsert={(columns, rows) => insertTable(text, setText, textarea, columns, rows)} />
        )}
        {markdown && text !== null && (
          <AddReference
            api={api}
            courseId={courseId}
            onInsert={(reference) => insertAtCursor(text, setText, textarea, reference)}
          />
        )}
        <div className="actions">
          <button type="submit" disabled={text === null || saving !== null}>
            Save
          </button>
          <button type="button" className="secondary" onClick={onCancel} disabled={saving !== null}>
            Cancel
          </button>
          {markdown && (
            <button type="button" aria-pressed={writing} onClick={() => onWriting(!writing)}>
              Writing assistant
            </button>
          )}
          {saving && (
            <span role="status" className="note">
              {saving}
            </span>
          )}
        </div>
      </form>
      {writing && text !== null && (
        <WritingAssistant
          api={api}
          courseId={courseId}
          subject={subject}
          topic={topic}
          text={text}
          setText={setText}
          textarea={textarea}
          onClose={() => onWriting(false)}
        />
      )}
    </>
  )
}

function sectionLabel(title: string, filename: string): string {
  return title || filename
}

// where a note on a passage opens: over the text, just above the passage, or just below it if it is near the top of
// the window, as wide as the note's form, from where the passage starts, as far as the reader goes
type Place = { top: number; left: number; width: number; above: boolean }

// the words selected in the text, to copy, highlight or take a note on, or make flashcards of, and where what to do
// with them opens; noting once the student chose to take a note on them. A note is on the words of one section, so
// words over several are copied or made flashcards of.
type Selection = {
  // the section they start in, and every section they are in
  section: number
  sections: number[]
  passage: string
  place: Place
  noting?: boolean
}

// the note's form is this wide, if the reader is, and this tall, or about
const NOTE_WIDTH = 352
const NOTE_HEIGHT = 220

function selectedPassage(body: HTMLElement | null): Selection | null {
  const selection = window.getSelection()
  const passage = selection?.toString().trim()
  if (!body || !selection || !passage || selection.rangeCount === 0) return null
  const sectionOf = (node: Node | null) =>
    (node instanceof Element ? node : node?.parentElement)?.closest<HTMLElement>('[data-section]')
  const start = sectionOf(selection.anchorNode)
  const end = sectionOf(selection.focusNode)
  if (!start || !end) return null
  // the sections from the first to the last, whichever way the words were selected
  const all = [...body.querySelectorAll<HTMLElement>('[data-section]')]
  const [from, to] = [all.indexOf(start), all.indexOf(end)].sort((a, b) => a - b)
  const sections = all.slice(from, to + 1).map((element) => Number(element.dataset.section))
  const words = selection.getRangeAt(0).getBoundingClientRect()
  const reader = body.getBoundingClientRect()
  const width = Math.min(NOTE_WIDTH, reader.width)
  const above = words.top > NOTE_HEIGHT
  return {
    section: Number(start.dataset.section),
    sections,
    passage,
    place: {
      top: (above ? words.top : words.bottom) - reader.top,
      left: Math.min(Math.max(0, words.left - reader.left), reader.width - width),
      width,
      above,
    },
  }
}

const escape = (text: string) => text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')

/** Where the passage is in the text of an element: the passage as it was selected, which may have run over lines and
 * across words in bold, in code or in a link, so between its words there may be any space, or none between blocks. */
function rangeOf(element: HTMLElement, passage: string): Range | null {
  const words = passage.split(/\s+/).filter(Boolean)
  if (words.length === 0) return null
  const nodes: { node: Text; at: number }[] = []
  let text = ''
  const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT)
  for (let node = walker.nextNode(); node; node = walker.nextNode()) {
    nodes.push({ node: node as Text, at: text.length })
    text += node.textContent ?? ''
  }
  const found = new RegExp(words.map(escape).join('\\s*')).exec(text)
  if (!found) return null
  const place = (offset: number, end: boolean) => {
    // the text node the offset is in; the end of a passage is in the node before, where it ends at a node's start
    let i = nodes.length - 1
    while (i > 0 && (end ? nodes[i].at >= offset : nodes[i].at > offset)) i--
    return { node: nodes[i].node, offset: offset - nodes[i].at }
  }
  const from = place(found.index, false)
  const to = place(found.index + found[0].length, true)
  const range = document.createRange()
  range.setStart(from.node, from.offset)
  range.setEnd(to.node, to.offset)
  return range
}

// the name the highlights of the passages are painted under, in the style sheet
const HIGHLIGHTS = 'passages'

/** Paints the passages that have notes or are highlighted, in the sections of the text, in light yellow. */
function paintPassages(text: HTMLElement | null, notes: Note[]) {
  if (typeof CSS === 'undefined' || !('highlights' in CSS)) return
  const ranges: Range[] = []
  for (const note of notes) {
    if (!note.passage || note.section === null || !text) continue
    const section = text.querySelector<HTMLElement>(`[data-section="${note.section}"]`)
    const range = section && rangeOf(section, note.passage)
    if (range) ranges.push(range)
  }
  CSS.highlights.set(HIGHLIGHTS, new Highlight(...ranges))
}

/** Copies the words: to the clipboard, or, where the page may not use it, as the browser copies a selection. */
async function copy(words: string): Promise<void> {
  try {
    await navigator.clipboard.writeText(words)
  } catch {
    if (!document.execCommand('copy')) throw new Error('Could not copy the passage')
  }
}

type SelectionActionsProps = {
  place: Place
  // whether the words are of one section, so they can be highlighted or noted
  single: boolean
  onCopy: () => Promise<void>
  onHighlight: () => Promise<void>
  onNote: () => void
  onFlashcards: () => void
}

/** What to do with the selected words: copy, highlight, take a note on them, or make flashcards of the sections they
 * are in. The buttons take no focus, so the words stay selected, to copy as usual too. */
function SelectionActions({ place, single, onCopy, onHighlight, onNote, onFlashcards }: SelectionActionsProps) {
  const [copied, setCopied] = useState(false)
  return (
    <div
      role="toolbar"
      aria-label="Selection"
      className={`selection-actions card ${place.above ? 'above' : 'below'}`}
      style={{ top: place.top, left: place.left }}
      onMouseDown={(e) => e.preventDefault()}
    >
      <button
        type="button"
        className="secondary"
        onClick={async () => {
          await onCopy()
          setCopied(true)
        }}
      >
        <Icon name={copied ? 'check' : 'copy'} />
        {copied ? 'Copied' : 'Copy'}
      </button>
      {single && (
        <>
          <button type="button" className="secondary" onClick={onHighlight}>
            <Icon name="highlight" />
            Highlight
          </button>
          <button type="button" className="secondary" onClick={onNote}>
            <Icon name="note" />
            Note
          </button>
        </>
      )}
      <button type="button" className="secondary" onClick={onFlashcards}>
        <Icon name="cards" />
        Flashcards
      </button>
    </div>
  )
}

type NoteFormProps = {
  label: string
  onSave: (text: string) => Promise<void>
  onCancel: () => void
  // where to open it over the text, by the passage it is on
  place?: Place
}

function NoteForm({ label, onSave, onCancel, place }: NoteFormProps) {
  const [text, setText] = useState('')
  return (
    <form
      className={
        place === undefined ? 'note-form card' : `note-form card by-passage ${place.above ? 'above' : 'below'}`
      }
      style={place === undefined ? undefined : { top: place.top, left: place.left, width: place.width }}
      aria-label="New note"
      onSubmit={async (e) => {
        e.preventDefault()
        await onSave(text)
      }}
    >
      <p className="note">{label}</p>
      <label>
        Note
        <textarea value={text} onChange={(e) => setText(e.target.value)} rows={3} required autoFocus />
      </label>
      <div className="actions">
        <button type="submit">Save note</button>
        <button type="button" className="secondary" onClick={onCancel}>
          Cancel
        </button>
      </div>
    </form>
  )
}

export function Reader({ api, courseId, documentId, section, canEdit, onClose, paper }: Props) {
  const [material, setMaterial] = useState<OpenedMaterial | null>(null)
  const isPaper = paper !== undefined
  const [position, setPosition] = useState<number | null>(null)
  const [parts, setParts] = useState<SectionText[]>([])
  const [notes, setNotes] = useState<Note[]>([])
  const [selection, setSelection] = useState<Selection | null>(null)
  // a new note on the video, at this moment
  const [moment, setMoment] = useState<number | null>(null)
  // where the video is, for the "Add note at" button
  const [playhead, setPlayhead] = useState(0)
  const [error, setError] = useState<string | null>(null)
  const [editing, setEditing] = useState(false)
  // the assistant takes the place of the notes beside the text while it's open
  const [assistant, setAssistant] = useState(false)
  // the student's audio of the material, likewise
  const [listening, setListening] = useState(false)
  // the comprehension assistant, likewise
  const [checking, setChecking] = useState(false)
  // the flashcards panel, open with these sections ticked, or closed
  const [deckOf, setDeckOf] = useState<number[] | null>(null)
  // the writing assistant, beside the material while it is edited
  const [writing, setWriting] = useState(false)
  // the subject's tools, e.g. the Go or Python editor, take their place too; what is in one stays while the material
  // is open
  const tools = useSubjectTools(api, courseId, material?.subject).filter(() => material?.kind === 'text')
  const programs = useProgramEditors(tools)
  // bumped when the material was edited, so it's opened again
  const [version, setVersion] = useState(0)
  // the images a Markdown material refers to, which it has or is missing
  const [images, setImages] = useState<MaterialImages | null>(null)
  // the references a Markdown material makes to the rest of its course, and what each refers to
  const [references, setReferences] = useState<Reference[] | null>(null)
  // that the text just saved has broken references
  const [saved, setSaved] = useState<string | null>(null)
  // the materials before and after this one, to read on
  const [neighbours, setNeighbours] = useState<Neighbours | null>(null)
  // whether the student has finished the material, once known
  const [finished, setFinished] = useState<boolean | null>(null)
  // the course's topics, for what the material's subject and topic are called
  const [topics, setTopics] = useState<Topic[]>([])
  const video = useRef<HTMLVideoElement>(null)
  const body = useRef<HTMLDivElement>(null)
  const text = useRef<HTMLElement>(null)
  // the panel beside the text, as wide as the student made it by moving the line between them, if they did
  const besideRef = useRef<HTMLDivElement>(null)
  const [panelWidth, setPanelWidth] = useState<number | null>(keptWidth)
  // the material being edited, with the tool beside it
  const editBox = useRef<HTMLDivElement>(null)
  // the passages with notes, painted over the text once it is shown
  useEffect(() => paintPassages(text.current, notes), [notes, parts, material])
  useEffect(
    () => () => void (typeof CSS !== 'undefined' && 'highlights' in CSS && CSS.highlights.delete(HIGHLIGHTS)),
    [],
  )

  // Escape puts away what to do with the selected words
  useEffect(() => {
    if (!selection || selection.noting) return
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setSelection(null)
    }
    document.addEventListener('keydown', onKey)
    return () => document.removeEventListener('keydown', onKey)
  }, [selection])

  const loadNotes = useCallback(() => {
    api.notes(courseId, documentId).then(setNotes, (e: Error) => setError(e.message))
  }, [api, courseId, documentId])

  // the section to go to once the text is shown: the one the material is opened at
  const goingTo = useRef<number | null>(null)
  // where going to a section left the page: while it is still there, the section being read is the one gone to,
  // even if another heading is nearer the top, e.g. at the end of the page
  const jumpedTo = useRef<number | null>(null)
  // the sections already told to the platform as opened, so each is told once
  const told = useRef<Set<number>>(new Set())
  const toldLater = useRef<ReturnType<typeof setTimeout> | null>(null)
  // the header of the reader, which stays in view; its height is where the text starts under it
  const top = useRef<HTMLDivElement>(null)
  const [topHeight, setTopHeight] = useState(0)

  useEffect(() => {
    api.openMaterial(courseId, documentId).then(
      (opened) => {
        setMaterial(opened)
        const at = opened.sections.find((s) => s.position === section) ?? opened.sections[0]
        setPosition(at?.position ?? null)
        goingTo.current = section !== undefined && at ? at.position : null
        loadNotes()
      },
      (e: Error) => setError(e.message),
    )
  }, [api, courseId, documentId, section, loadNotes, version])

  useEffect(() => {
    const header = top.current
    if (!header || typeof ResizeObserver === 'undefined') return
    const observer = new ResizeObserver(() => setTopHeight(header.getBoundingClientRect().height))
    observer.observe(header)
    return () => observer.disconnect()
  }, [])

  // the section is opened: what the student has read is kept, though the sections aren't marked
  const markOpened = useCallback(
    (at: number) => {
      if (toldLater.current) clearTimeout(toldLater.current)
      if (told.current.has(at)) return
      told.current.add(at)
      // the student can read on without it, so a failure isn't shown
      api.openedSection(courseId, documentId, at).then(
        (progress) => progress.opened.forEach((p) => told.current.add(p)),
        () => told.current.delete(at),
      )
    },
    [api, courseId, documentId],
  )

  useEffect(() => {
    told.current = new Set()
  }, [courseId, documentId])

  // the page scrolls to the section, which is then the one being read
  const jumpTo = useCallback(
    (at: number) => {
      setPosition(at)
      markOpened(at)
      const shown = text.current?.querySelector<HTMLElement>(`:scope > section[data-section="${at}"]`)
      if (!shown) return
      shown.scrollIntoView({ block: 'start' })
      jumpedTo.current = window.scrollY
    },
    [markOpened],
  )

  useEffect(() => {
    if (material?.content_type !== 'text/markdown') return
    api.images(courseId, documentId).then(setImages, (e: Error) => setError(e.message))
    api.references(courseId, documentId).then(setReferences, (e: Error) => setError(e.message))
  }, [api, courseId, documentId, material, version])

  useEffect(() => {
    if (isPaper) return
    api.neighbours(courseId, documentId).then(setNeighbours, () => setNeighbours(null))
  }, [api, courseId, documentId, isPaper])

  useEffect(() => {
    if (isPaper) return
    setFinished(null)
    api.progress(courseId, documentId).then(
      (progress) => setFinished(progress.finished),
      () => setFinished(null),
    )
  }, [api, courseId, documentId, isPaper])

  async function toggleFinished() {
    try {
      setFinished((await api.finish(courseId, documentId, !finished)).finished)
    } catch (e) {
      setError((e as Error).message)
    }
  }

  useEffect(() => {
    if (isPaper) return
    api
      .courses()
      .then((courses) => {
        const course = courses.find((c) => c.id === courseId)
        return course ? api.topics(course.name) : []
      })
      .then(setTopics, () => setTopics([]))
  }, [api, courseId, isPaper])

  // the whole of the text, every section in order: choosing a section goes to it in the text
  useEffect(() => {
    if (material?.kind !== 'text') return
    api.readContents(courseId, documentId).then(setParts, (e: Error) => setError(e.message))
  }, [api, courseId, documentId, material])

  // once the text is shown, it is at the section it was opened at, which is opened
  useEffect(() => {
    if (parts.length === 0 || position === null) return
    if (goingTo.current !== null) {
      const at = goingTo.current
      goingTo.current = null
      jumpTo(at)
    } else {
      markOpened(position)
    }
    // only when the text is shown: the section being read changes as the student scrolls, which is handled below
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [parts])

  // the section being read is the last one whose heading has been scrolled past the header; a section the student
  // stays in for a moment is opened
  useEffect(() => {
    if (material?.kind !== 'text' || parts.length === 0) return
    let frame = 0
    const follow = () => {
      frame = 0
      const article = text.current
      if (!article) return
      if (jumpedTo.current !== null && Math.abs(window.scrollY - jumpedTo.current) < 2) return
      jumpedTo.current = null
      const shown = Array.from(article.querySelectorAll<HTMLElement>(':scope > section[data-section]'))
      if (shown.length === 0) return
      const line = (top.current?.getBoundingClientRect().bottom ?? 0) + 24
      let current = shown[0]
      for (const s of shown) {
        if (s.getBoundingClientRect().top > line) break
        current = s
      }
      // at the end of the page the last sections can't reach the header: the last one in view is being read
      const page = document.documentElement
      if (window.innerHeight + window.scrollY >= page.scrollHeight - 2) {
        current = shown.filter((s) => s.getBoundingClientRect().top < window.innerHeight).pop() ?? current
      }
      const at = Number(current.dataset.section)
      setPosition(at)
      if (toldLater.current) clearTimeout(toldLater.current)
      toldLater.current = setTimeout(() => markOpened(at), 800)
    }
    const onScroll = () => {
      if (!frame) frame = requestAnimationFrame(follow)
    }
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => {
      window.removeEventListener('scroll', onScroll)
      if (frame) cancelAnimationFrame(frame)
      if (toldLater.current) clearTimeout(toldLater.current)
    }
  }, [material, parts, markOpened])

  // the uploaded file, or a converted material as it is now
  async function download(asItIsNow = false) {
    if (!material) return
    try {
      const file = await (asItIsNow ? api.export(courseId, documentId) : api.download(courseId, documentId))
      const url = URL.createObjectURL(file.blob)
      const link = document.createElement('a')
      link.href = url
      link.download = file.filename ?? material.filename
      link.click()
      URL.revokeObjectURL(url)
    } catch (e) {
      setError((e as Error).message)
    }
  }

  async function addNote(note: NewNote) {
    try {
      await api.addNote(courseId, documentId, note)
      setSelection(null)
      setMoment(null)
      window.getSelection()?.removeAllRanges()
      setError(null)
      loadNotes()
    } catch (e) {
      setError((e as Error).message)
    }
  }

  async function changeNote(note: Note, text: string) {
    try {
      await api.changeNote(note.id, text)
      loadNotes()
    } catch (e) {
      setError((e as Error).message)
    }
  }

  async function deleteNote(note: Note) {
    try {
      await api.deleteNote(note.id)
      loadNotes()
    } catch (e) {
      setError((e as Error).message)
    }
  }

  function goTo(note: Note) {
    if (note.at_seconds !== null && video.current) {
      video.current.currentTime = note.at_seconds
      void video.current.play().catch(() => undefined)
    } else if (note.section !== null) {
      jumpTo(note.section)
    }
  }

  /** opens the flashcards beside the text, with the sections ticked, closing what else is open there */
  function openFlashcards(ticked: number[]) {
    programs.close()
    setAssistant(false)
    setListening(false)
    setChecking(false)
    setDeckOf(ticked)
  }

  const editors = {
    languages: programs.languages,
    open: (language: Parameters<typeof programs.openCode>[0], code: string) => {
      setAssistant(false)
      setListening(false)
      setChecking(false)
      setDeckOf(null)
      programs.openCode(language, code)
    },
  }

  const toolPanel = programs.language && (
    <ProgramEditor
      key={programs.language.id}
      api={api}
      language={programs.language}
      source={programs.source}
      onChange={programs.setSource}
      onClose={programs.close}
    />
  )

  const beside = toolPanel ? (
    toolPanel
  ) : assistant ? (
    <Assistant
      key={documentId}
      api={api}
      where={{
        course_id: courseId,
        document_id: documentId,
        section: material?.kind === 'text' ? position : null,
      }}
      label={paper?.title || material?.filename || ''}
      onClose={() => setAssistant(false)}
    />
  ) : deckOf && material ? (
    <FlashcardsPanel
      key={`${documentId}:${deckOf.join(',')}`}
      api={api}
      courseId={courseId}
      documentId={documentId}
      sections={material.sections}
      ticked={deckOf}
      name={(section) => sectionLabel(section.title, material.filename)}
      label={paper?.title || material.filename}
      onClose={() => setDeckOf(null)}
    />
  ) : checking ? (
    <ComprehensionPanel
      key={documentId}
      api={api}
      of={[
        ...(position !== null
          ? [
              {
                label: `this section (${parts.find((part) => part.section.position === position)?.section.title || 'the one being read'})`,
                scope: {
                  course_id: courseId,
                  document_id: documentId,
                  section: position,
                },
              },
            ]
          : []),
        {
          label: 'the whole material',
          scope: { course_id: courseId, document_id: documentId },
        },
      ]}
      label={paper?.title || material?.filename || ''}
      onClose={() => setChecking(false)}
    />
  ) : listening ? (
    <AudioPanel
      key={documentId}
      api={api}
      courseId={courseId}
      documentId={documentId}
      label={paper?.title || material?.filename || ''}
      onClose={() => setListening(false)}
    />
  ) : (
    <NotesPanel notes={notes} onGoTo={goTo} onChange={changeNote} onDelete={deleteNote} />
  )
  const markdown = material?.content_type === 'text/markdown'
  // a panel the student works in is beside the text, rather than the notes
  const withPanel = Boolean(assistant || listening || checking || deckOf || toolPanel)
  // at the bottom of the material, where the student is once they have studied it
  const finishButton = material && !isPaper && finished !== null && (
    <div className="finish-material">
      <button
        type="button"
        className={finished ? 'secondary finish finished' : 'secondary finish'}
        aria-pressed={finished}
        onClick={toggleFinished}
      >
        {!finished && <Icon name="check" />}
        {finished ? '✓ Finished' : 'Mark as finished'}
      </button>
    </div>
  )

  return (
    <section
      className="reader"
      aria-labelledby="reader-title"
      style={{ '--reader-top': `${topHeight}px` } as CSSProperties}
    >
      {/* the material's name and actions, and the materials before and after it, stay in view as the text scrolls */}
      <div className="reader-top" ref={top}>
        <header className="reader-header">
          <button type="button" className="secondary back" onClick={() => onClose(material)}>
            ← Back
          </button>
          <h2 id="reader-title">{material ? paper?.title || material.filename : 'Opening…'}</h2>
          {material && (
            <>
              <span className="note">
                {paper
                  ? `${paper.collection} · ${material.filename}`
                  : `${namesOf(topics).subject(material.subject)} › ${namesOf(topics).topic(material.subject, material.topic)}`}
              </span>
              <div role="group" aria-label="Material actions" className="reader-actions">
                {canEdit && EDITABLE.includes(material.content_type) && !editing && (
                  <button
                    type="button"
                    onClick={() => {
                      setSaved(null)
                      setEditing(true)
                    }}
                  >
                    <Icon name="edit" />
                    Edit
                  </button>
                )}
                {material.converted_from ? (
                  <>
                    <button type="button" onClick={() => download()}>
                      <Icon name="download" />
                      Download original
                    </button>
                    <button type="button" onClick={() => download(true)}>
                      <Icon name="download" />
                      Download as {material.converted_from.toUpperCase()}
                    </button>
                  </>
                ) : (
                  <button type="button" onClick={() => download()}>
                    <Icon name="download" />
                    Download
                  </button>
                )}
                <button
                  type="button"
                  aria-pressed={assistant}
                  onClick={() => {
                    programs.close()
                    setListening(false)
                    setChecking(false)
                    setDeckOf(null)
                    setAssistant(!assistant)
                  }}
                >
                  <Icon name="ai" />
                  AI
                </button>
                {material.kind === 'text' && (
                  <button
                    type="button"
                    aria-pressed={checking}
                    onClick={() => {
                      programs.close()
                      setAssistant(false)
                      setListening(false)
                      setDeckOf(null)
                      setChecking(!checking)
                    }}
                  >
                    <Icon name="understanding" />
                    Check understanding
                  </button>
                )}
                {material.kind === 'text' && (
                  <button
                    type="button"
                    aria-pressed={deckOf !== null}
                    onClick={() => (deckOf ? setDeckOf(null) : openFlashcards(position !== null ? [position] : []))}
                  >
                    <Icon name="cards" />
                    Flashcards
                  </button>
                )}
                {material.kind === 'text' && (
                  <button
                    type="button"
                    aria-pressed={listening}
                    onClick={() => {
                      programs.close()
                      setAssistant(false)
                      setChecking(false)
                      setDeckOf(null)
                      setListening(!listening)
                    }}
                  >
                    <Icon name="audio" />
                    Audio
                  </button>
                )}
                <ToolsMenu
                  tools={tools}
                  open={programs.language?.id ?? null}
                  onOpen={(tool) => {
                    setAssistant(false)
                    setListening(false)
                    setChecking(false)
                    setDeckOf(null)
                    setWriting(false)
                    programs.toggle(tool)
                  }}
                />
              </div>
            </>
          )}
        </header>

        {error && (
          <p role="alert" className="error">
            {error}
          </p>
        )}

        {material && !isPaper && (neighbours?.previous || neighbours?.next) && (
          <nav className="reading-order" aria-label="Reading order">
            {neighbours?.previous && (
              <a
                className="button secondary previous"
                href={href({
                  page: 'material',
                  courseId,
                  documentId: neighbours.previous.material.document_id,
                })}
              >
                ← Previous: {neighbours.previous.name}
              </a>
            )}
            {neighbours?.next && (
              <a
                className="button secondary next"
                href={href({
                  page: 'material',
                  courseId,
                  documentId: neighbours.next.material.document_id,
                })}
              >
                Next: {neighbours.next.name} →
              </a>
            )}
          </nav>
        )}
      </div>

      {saved && !editing && (
        <p role="status" className="warning">
          {saved}
        </p>
      )}

      {editing && (
        <div
          ref={editBox}
          className={toolPanel || writing ? 'edit-beside with-tool' : 'edit-beside'}
          style={
            (toolPanel || writing) && panelWidth !== null
              ? ({ '--panel-width': `${panelWidth}px` } as CSSProperties)
              : undefined
          }
        >
          <Editor
            api={api}
            courseId={courseId}
            documentId={documentId}
            markdown={material?.content_type === 'text/markdown'}
            subject={material?.subject ?? ''}
            topic={material?.topic ?? ''}
            writing={writing && !toolPanel}
            onWriting={(open) => {
              if (open) programs.close()
              setWriting(open)
            }}
            onCancel={() => {
              setWriting(false)
              setEditing(false)
            }}
            onSaved={(broken) => {
              setWriting(false)
              setSaved(brokenReferences(material?.filename ?? 'The material', broken))
              setEditing(false)
              setVersion((v) => v + 1)
            }}
          />
          {toolPanel}
          {(toolPanel || writing) && <EditResizeLine box={editBox} onWidth={setPanelWidth} />}
        </div>
      )}

      {!editing && material?.kind === 'video' && (
        <div className={assistant ? 'reader-body video with-assistant' : 'reader-body video'}>
          <div>
            <video
              ref={video}
              controls
              preload="metadata"
              src={api.fileUrl(courseId, documentId)}
              aria-label={material.filename}
              onTimeUpdate={(e) => setPlayhead(e.currentTarget.currentTime)}
            />
            {moment === null ? (
              <button type="button" onClick={() => setMoment(playhead)}>
                Add note at {formatMoment(playhead)}
              </button>
            ) : (
              <NoteForm
                label={`At ${formatMoment(moment)}`}
                onSave={(text) => addNote({ text, at_seconds: moment })}
                onCancel={() => setMoment(null)}
              />
            )}
            {finishButton}
          </div>
          {beside}
        </div>
      )}

      {!editing && material?.kind === 'text' && (
        <div
          ref={body}
          className={withPanel ? 'reader-body with-assistant' : 'reader-body'}
          style={
            withPanel && panelWidth !== null
              ? ({ '--panel-width': `${panelWidth}px` } as CSSProperties)
              : undefined
          }
        >
          <nav aria-label="Sections" className="outline">
            <ol>
              {material.sections.map((section) => (
                <li key={section.position} style={{ paddingLeft: `${(section.level - 1) * 0.9}rem` }}>
                  <button
                    type="button"
                    className={section.position === position ? 'section-link selected' : 'section-link'}
                    aria-current={section.position === position ? 'true' : undefined}
                    onClick={() => jumpTo(section.position)}
                  >
                    {sectionLabel(section.title, material.filename)}
                  </button>
                </li>
              ))}
            </ol>
          </nav>

          <article
            className="section-text"
            aria-label="Section text"
            ref={text}
            onMouseUp={() => setSelection(selectedPassage(body.current))}
          >
            {parts.map(({ section, content }) => {
              const Heading = section.level <= 1 ? 'h3' : section.level === 2 ? 'h4' : 'h5'
              return (
                <section key={section.position} data-section={section.position}>
                  <Heading>{sectionLabel(section.title, material.filename)}</Heading>
                  {markdown ? (
                    <Markdown
                      text={content}
                      headingOffset={3}
                      image={materialImages(api, courseId, documentId, images, canEdit ? setImages : undefined)}
                      reference={referenceLinks(courseId, references)}
                      editors={editors}
                    />
                  ) : (
                    content
                      .split(/\n\s*\n/)
                      .filter((paragraph) => paragraph.trim())
                      .map((paragraph, j) => <p key={j}>{paragraph}</p>)
                  )}
                </section>
              )
            })}
            {finishButton}
          </article>

          {withPanel && <ResizeLine panel={besideRef} text={text} onWidth={setPanelWidth} />}
          <div className="beside" ref={besideRef}>
            {beside}
          </div>

          {selection && !selection.noting && (
            <SelectionActions
              key={`${selection.section}:${selection.passage}`}
              place={selection.place}
              single={selection.sections.length === 1}
              onCopy={() => copy(selection.passage).catch((e: Error) => setError(e.message))}
              onFlashcards={() => {
                openFlashcards(selection.sections)
                setSelection(null)
              }}
              onHighlight={() =>
                addNote({
                  text: '',
                  section: selection.section,
                  passage: selection.passage,
                })
              }
              onNote={() => setSelection({ ...selection, noting: true })}
            />
          )}

          {selection?.noting && (
            <NoteForm
              label={`On “${selection.passage}”`}
              place={selection.place}
              onSave={(text) =>
                addNote({
                  text,
                  section: selection.section,
                  passage: selection.passage,
                })
              }
              onCancel={() => setSelection(null)}
            />
          )}
        </div>
      )}
    </section>
  )
}
