import type { AuthConfig, Identity } from './auth'
import { providerHeader } from './providers'
export type Health = {
  status: 'ok' | 'degraded'
  // platform service name to its status, e.g. SERVING or NOT_SERVING
  services: Record<string, string>
  error: string | null
  // the model providers whose keys the app is missing, e.g. anthropic
  missing_keys: string[]
}

export type Me = {
  student: string
  // whether the student can give the app the keys it is missing
  admin: boolean
}

/** The provider and model the AI answers with (features/ai_model.feature). */
export type AIModel = {
  provider: string
  model: string
  // some of each provider's models, and the one each uses unless another is chosen
  suggested: Record<string, string[]>
  defaults: Record<string, string>
  // whether the app has each provider's key, and whether its settings give it, which is used rather than one given
  keys: Record<string, boolean>
  in_settings: Record<string, boolean>
}

/** Whether the app has a model provider's key, and whether its settings give it; never the key itself. */
export type KeyState = {
  provider: string
  given: boolean
  in_settings: boolean
}

export type Account = {
  // how the student signs in: by name, as in development, or with Cognito, which keeps their email and password
  signs_in_with: 'name' | 'cognito'
  email: string | null
}

export type Role = 'owner' | 'reader'

export type Course = {
  id: string
  // in its links: lowercase words joined by hyphens
  name: string
  // what it is called
  title: string
  owner: string
  role: Role
}

export type Member = {
  student: string
  role: Role
}

export type IngestStatus = 'pending' | 'running' | 'completed' | 'failed'

export type Material = {
  document_id: string
  course: string
  course_id: string
  subject: string
  topic: string
  filename: string
  status: IngestStatus
  kind: 'text' | 'video'
  duration_seconds: number | null
  // what a PDF or an EPUB was converted from, to Markdown; its original can be downloaded too
  converted_from: 'pdf' | 'epub' | null
  // why it could not be processed, e.g. a PDF without text
  error: string | null
}

/** What can be attached to a subject, e.g. a compiler. */
export type Tool = {
  id: string
  name: string
  kind: string
}

export type Subject = {
  // its id, in links and references
  subject: string
  // what it is called
  name: string
  // how many topics it has
  topics: number
  // the tools attached to it, by id
  tools: string[]
  // the version of its logo, which changes with it; null if it has none (features/subject_logos.feature)
  logo: string | null
}

export type Topic = {
  // the ids of the subject and topic, in links and references
  subject: string
  topic: string
  // how many materials it has
  materials: number
  // what they are called
  subject_name: string
  name: string
}

/** A collection of papers, under My Papers: shared and deleted as a course is. */
export type Collection = Course & {
  // how many papers it has
  papers: number
}

/** What a paper is, as far as it tells, or as its collection's owners have said. */
export type PaperDetails = {
  title: string
  authors: string[]
  year: number | null
  venue: string
  doi: string
}

/** A paper: material of its collection, read, noted and asked about as material is, with its details. */
export type Paper = {
  material: Material
  details: PaperDetails
}

export type Upload = {
  job_id: string
  document_id: string
  course_id: string
  status: IngestStatus
  // the references of a Markdown material to what its course doesn't have, as written
  broken_references: string[]
}

/** A reference in a Markdown material to a topic, a material or a section of its course, e.g. [[subject/topic]]. */
export type Reference = {
  // as written, e.g. "[[numerical-methods/finite-elements|the FEM topic]]"
  written: string
  shown_as: string
  // 'nothing' if the course doesn't have what it refers to: the reference is broken
  refers_to: 'topic' | 'material' | 'section' | 'nothing'
  subject: string | null
  topic: string | null
  material: string | null
  document_id: string | null
  section: string | null
  // the section's position in its material, to open it there
  position: number | null
}

/** A material that refers to a topic. */
export type Mention = {
  subject: string
  topic: string
  material: string
  document_id: string
}

export type TopicMentions = {
  subject: string
  topic: string
  mentioned_in: Mention[]
}

/** The materials before and after one in its subject, to read on. */
// a topic to go on to, at its first material
export type TopicToRead = { subject: string; topic: string; name: string; material: Material }

export type Neighbours = {
  previous: TopicToRead | null
  next: TopicToRead | null
}

export type GeneratedKind = 'revision notes' | 'cheat sheet' | 'combined notes' | 'worked examples'

/** Material the AI wrote, not saved until the student saves it. */
export type Generated = {
  name: string
  // Markdown, citing its sources with references to them
  text: string
}

export type IngestJob = {
  job_id: string
  document_id: string
  status: IngestStatus
  error: string | null
}

export type Section = {
  position: number
  // empty for text before a document's first heading
  title: string
  // 1 for a chapter, 2 for a heading within it, and so on
  level: number
  page_start: number | null
  page_end: number | null
}

export type SectionText = {
  section: Section
  // the section's own text, without its subsections'
  content: string
}

export type OpenedMaterial = {
  course_id: string
  document_id: string
  filename: string
  subject: string
  topic: string
  kind: 'text' | 'video'
  content_type: string
  duration_seconds: number | null
  converted_from: 'pdf' | 'epub' | null
  sections: Section[]
}

export type Note = {
  id: string
  course_id: string
  document_id: string
  // on a text
  section: number | null
  section_title: string | null
  passage: string | null
  // on a video
  at_seconds: number | null
  text: string
  created_at: string
  updated_at: string
}

export type NewNote = { text: string } & ({ section: number; passage: string } | { at_seconds: number })

/** A subject's lessons being made from a document: a topic of each of its headings (features/lessons.feature). */
export type LessonImport = {
  id: string
  course_id: string
  subject: string
  filename: string
  status: IngestStatus
  // why they could not be made, e.g. a PDF without text
  error: string | null
  // the ids of the topics made, in the order of the document
  topics: string[]
}

/** A document a subject's lessons were made from, kept as theirs; each lesson's material downloads it. */
export type Original = {
  document_id: string
  filename: string
  content_type: string
  // the lessons made from it, in the subject's order
  lessons: { topic: string; document_id: string }[]
}

/** What a summary, a quiz, a deck of flashcards or a comprehension check is about: a section of a document, several
 * sections of one, a whole document, a topic, or (for a comprehension check) a whole subject. */
export type Scope = {
  course_id: string
  document_id?: string | null
  section?: number | null
  // several sections of the document, by position
  sections?: number[] | null
  subject?: string | null
  topic?: string | null
}

export type Source = {
  document_id: string
  filename: string
  section: number
  title: string
}

export type OutOfDate = { added: string[]; removed: string[]; edited: string[] }

export type Summary = {
  id: string
  scope: Scope
  content: string
  sources: Source[]
  created_at: string
  out_of_date: OutOfDate | null
}

export type Question = {
  question: string
  choices: string[]
  source: Source
}

export type Quiz = {
  id: string
  scope: Scope
  questions: Question[]
  sources: Source[]
  created_at: string
  out_of_date: OutOfDate | null
}

export type QuestionResult = {
  question: string
  chosen: number | null
  correct: boolean
  correct_choice: number
  source: Source
}

export type Attempt = {
  id: string
  quiz_id: string
  score: number
  total: number
  results: QuestionResult[]
  created_at: string
}

export type Card = {
  id: string
  front: string
  back: string
  source: Source
}

export type Deck = {
  id: string
  scope: Scope
  cards: Card[]
  sources: Source[]
  created_at: string
  out_of_date: OutOfDate | null
}

/** What a Go program printed, and how it ended: exit_code is null if it was stopped. */
/** How a student's program ran, in Go or Python. */
export type ProgramRun = {
  output: string
  exit_code: number | null
  timed_out: boolean
  truncated: boolean
}

/** How well the student remembered a card they reviewed, which decides when it is due again. */
export type Remembered = 'again' | 'hard' | 'good' | 'easy'

export type ReviewCard = {
  id: string
  deck_id: string
  course_id: string
  front: string
  back: string
  source: Source
  // the subject of its material, by id and by name; none for a paper
  subject?: string
  subject_name?: string
  due_at: string
  interval_days: number
  reviewed_at: string | null
}

/** The cards due for review, oldest due first, and when the next of the others is due. */
export type Due = {
  cards: ReviewCard[]
  next_due_at: string | null
}

/** A review of a card, as it was made. */
export type ReviewRecord = {
  id: string
  card_id: string
  course_id: string
  document_id: string
  // the subject of its material, by id and by name; none for a paper
  subject?: string
  subject_name?: string
  front: string
  answer: Remembered
  due_at: string
  ease_before: number
  ease_after: number
  interval_before: number
  // days until it was due again; 0: in 10 minutes
  interval_after: number
  reviewed_at: string
}

/** How many sections a material has, and the positions of those the student has opened. */
export type ReadingProgress = {
  sections: number
  opened: number[]
  // whether the student has said they have studied it
  finished: boolean
}

/** How many of a subject's materials the student has finished, of all of them (features/finishing_material.feature). */
export type SubjectProgress = {
  materials: number
  finished: number
  // rounded down, so 100 is every material finished
  percent: number
  finished_documents: string[]
}

/** Tokens the AI has used, and in how many calls to it. */
export type Spent = {
  requests: number
  input_tokens: number
  output_tokens: number
}

/** The tokens the AI has used for the student over the last days, in all, by purpose and by model. */
export type Usage = Spent & {
  days: number
  purposes: (Spent & { purpose: string })[]
  models: (Spent & { provider: string; model: string })[]
}

export type StudentUsage = Spent & { student: string }

/** What the assistant is doing as it replies: thinking what the request is, searching the material, writing an
 * answer, or writing a summary, a quiz or flashcards. */
export type Doing = 'thinking' | 'searching' | 'writing' | 'summary' | 'quiz' | 'flashcards'

/** What the student is told as the assistant replies: what it is doing; a piece of an answer's text as it is
 * written; or that the answer is being written again, its text so far no longer the answer. */
export type Progress = { type: 'status'; status: Doing } | { type: 'text'; text: string } | { type: 'restart' }

/** An event of a reply as it is made: progress, then the turn, or what went wrong. */
type ReplyEvent = Progress | { type: 'turn'; turn: Turn } | { type: 'error'; detail: string }

/** What the student asked the assistant, and its reply: an answer citing sections, a summary, a quiz or flashcards. */
export type Turn = {
  id: string
  question: string
  kind: 'answer' | 'summary' | 'quiz' | 'flashcards' | 'chat' | 'declined'
  // an answer's text; for a summary, a quiz or flashcards, what the assistant says of it
  answer: string
  // whether the material covers the question
  covered: boolean
  sources: Source[]
  // null once deleted with their material
  summary: Summary | null
  quiz: Quiz | null
  deck: Deck | null
  created_at: string
  // the student's thumbs up or down of the reply, if they rated it
  rating: Rating | null
}

export type Rating = 'up' | 'down'

export type Conversation = {
  id: string | null
  turns: Turn[]
}

function scopeQuery(scope: Scope): string {
  const entries = Object.entries(scope).filter(([, value]) => value !== null && value !== undefined)
  return new URLSearchParams(entries.map(([key, value]) => [key, String(value)])).toString()
}

export class ApiError extends Error {
  readonly status: number

  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

/** The images a Markdown material refers to, by the paths it refers to them by. */
export type MaterialImages = {
  images: string[]
  missing: string[]
}

/** A student's audio of a material: a narration the AI wrote of it, read aloud (features/material_audio.feature). */
export type MaterialAudio = {
  id: string
  course_id: string
  document_id: string
  status: 'generating' | 'ready' | 'failed'
  instructions: string
  // what the student last suggested to improve it
  suggestions: string
  // what the AI wrote, read aloud; empty while it is generating
  narration: string
  // the speech model it is read by
  model: string
  // why it failed
  error: string | null
  size: number
  created_at: string
  updated_at: string
}

/** A page of the web the writing assistant drew on. */
export type WebSource = { title: string; url: string }

/** What the writing assistant wrote: Markdown citing its sources by number, [1] the first (features/writing_assistant.feature). */
export type WritingReply = {
  reply: string
  sources: WebSource[]
  searched: boolean
  // the section of the material it is about, if it was asked about one
  section: string | null
  id: string
  // the student's thumbs up or down of it, if they rated it
  rating: Rating | null
}

/** What the student asks the writing assistant, with what they have written and the conversation so far. */
export type WritingRequest = {
  request: string
  draft: string
  section: string | null
  history: { request: string; reply: string }[]
  search_web: boolean
}

/** One of OpenAI's speech models, which reads the audio of a material aloud. */
export type SpeechModel = { id: string; name: string; follows_instructions: boolean }

/** The speech models to choose from, the app's own, and whether the app can speak (it needs its OpenAI key). */
export type SpeechModels = { models: SpeechModel[]; default: string; available: boolean }

/** How well the student understood what a question asked (features/comprehension.feature). */
export type Understood = 'yes' | 'partly' | 'no'

/** A question of a comprehension check, and once answered, the answer and how well it was understood. */
export type Exchange = {
  question: string
  source: Source
  answer: string | null
  spoken: boolean
  understood: Understood | null
  feedback: string | null
  cited: Source[]
}

export type Verdict = { summary: string; understood: string[]; to_study: Source[] }

/** A check of the student's understanding of a section, a material, a topic or a subject. */
export type ComprehensionCheck = {
  id: string
  scope: Scope
  exchanges: Exchange[]
  sources: Source[]
  verdict: Verdict | null
  created_at: string
  updated_at: string
  ended_at: string | null
  out_of_date: OutOfDate | null
}

/** One of OpenAI's transcription models, which hears what the student says (features/transcription.feature). */
export type TranscriptionModel = { id: string; name: string }

export type TranscriptionModels = { models: TranscriptionModel[]; default: string; available: boolean }

/** The GitHub repository a student pushes a subject to, as they see it; its token is never shown back. */
export type SubjectRepository = {
  course_id: string
  subject: string
  connected: boolean
  // e.g. maria/numerical-methods, or null when the subject isn't connected
  repository: string | null
  connected_at: string | null
  // the last push, if any
  pushed_at: string | null
  commit_sha: string | null
  commit_url: string | null
}

/** What a push did: none was made when nothing changed since the last. */
export type Pushed = {
  pushed: boolean
  commit_sha: string | null
  commit_url: string | null
  pushed_at: string | null
  // the files it wrote and removed, by path
  written: string[]
  removed: string[]
}

/** A file to save, with the name the backend gives it: a lesson's original is the whole document, e.g. fem.pdf. */
export type DownloadedFile = { blob: Blob; filename: string | null }

async function downloaded(response: Response): Promise<DownloadedFile> {
  const disposition = response.headers.get('Content-Disposition') ?? ''
  const encoded = /filename\*=UTF-8''([^;]+)/i.exec(disposition)?.[1]
  return { blob: await response.blob(), filename: encoded ? decodeURIComponent(encoded) : null }
}

/** How the backend signs students in; asked before anyone has. */
export async function authConfig(): Promise<AuthConfig> {
  const response = await fetch('/api/config')
  if (!response.ok) throw new ApiError(response.status, response.statusText)
  return response.json()
}

/** Calls the backend as a student: who they say they are, or who their Cognito sign-in says (see auth.ts). */
export class StudyApi {
  private readonly identity: Identity

  constructor(identity: Identity) {
    this.identity = identity
  }

  get student(): string {
    return this.identity.student
  }

  private async fetch(path: string, init: RequestInit = {}): Promise<Response> {
    const response = await fetch(`/api${path}`, {
      ...init,
      headers: { ...(await this.identity.headers()), ...providerHeader(), ...init.headers },
    })
    if (response.status === 401) this.identity.refused()
    if (!response.ok) {
      const body = await response.json().catch(() => ({}))
      const detail = typeof body.detail === 'string' ? body.detail : response.statusText
      throw new ApiError(response.status, detail)
    }
    return response
  }

  private async request<T>(path: string, init: RequestInit = {}): Promise<T> {
    return (await this.fetch(path, init)).json()
  }

  private materialPath(courseId: string, documentId: string): string {
    return `/courses/${encodeURIComponent(courseId)}/materials/${encodeURIComponent(documentId)}`
  }

  openMaterial(courseId: string, documentId: string): Promise<OpenedMaterial> {
    return this.request(this.materialPath(courseId, documentId))
  }

  /** The section at the position, followed by its subsections. */
  /** Tells the app the student was shown the section; the answer is what they have opened of the material. */
  /** What the student has opened of the material, and whether they have finished it. */
  progress(courseId: string, documentId: string): Promise<ReadingProgress> {
    return this.request(`${this.materialPath(courseId, documentId)}/progress`)
  }

  /** The student has studied the material, or, with `done` false, takes back that they have. */
  finish(courseId: string, documentId: string, done: boolean): Promise<ReadingProgress> {
    return this.request(`${this.materialPath(courseId, documentId)}/finished`, { method: done ? 'PUT' : 'DELETE' })
  }

  subjectProgress(courseId: string, subject: string): Promise<SubjectProgress> {
    return this.request(`/courses/${encodeURIComponent(courseId)}/subjects/${encodeURIComponent(subject)}/progress`)
  }

  openedSection(courseId: string, documentId: string, position: number): Promise<ReadingProgress> {
    return this.request(`${this.materialPath(courseId, documentId)}/sections/${position}/opened`, { method: 'POST' })
  }

  readSection(courseId: string, documentId: string, position: number): Promise<SectionText[]> {
    return this.request(`${this.materialPath(courseId, documentId)}/sections/${position}`)
  }

  /** Every section of the material, in order, each with its own text. */
  readContents(courseId: string, documentId: string): Promise<SectionText[]> {
    return this.request(`${this.materialPath(courseId, documentId)}/contents`)
  }

  /** The file's address for a <video> element, which can't send headers: who the student is goes in it. */
  fileUrl(courseId: string, documentId: string): string {
    const query = new URLSearchParams({ ...this.identity.linkQuery(), inline: 'true' })
    return `/api${this.materialPath(courseId, documentId)}/file?${query}`
  }

  notes(courseId: string, documentId: string): Promise<Note[]> {
    return this.request(`${this.materialPath(courseId, documentId)}/notes`)
  }

  addNote(courseId: string, documentId: string, note: NewNote): Promise<Note> {
    return this.request(`${this.materialPath(courseId, documentId)}/notes`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(note),
    })
  }

  changeNote(noteId: string, text: string): Promise<Note> {
    return this.request(`/notes/${encodeURIComponent(noteId)}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text }),
    })
  }

  /** A deck of flashcards of the scope, of as many cards: the saved one, unless a new one is asked for. */
  flashcards(scope: Scope, cards: number, fresh = false): Promise<Deck> {
    return this.request('/flashcards', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ...scope, cards, new: fresh }),
    })
  }

  /** The student's audio of the material, or null if they have none. */
  audio(courseId: string, documentId: string): Promise<MaterialAudio | null> {
    return this.request(`${this.materialPath(courseId, documentId)}/audio`)
  }

  /** What the writing assistant writes for a material in the topic. */
  writingAssistant(courseId: string, subject: string, topic: string, asked: WritingRequest): Promise<WritingReply> {
    const where = [courseId, subject, topic].map(encodeURIComponent)
    return this.request(`/courses/${where[0]}/subjects/${where[1]}/topics/${where[2]}/writing-assistant`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(asked),
    })
  }

  /** The student's thumbs up or down of a reply of the writing assistant; null takes it back. */
  rateWriting(replyId: string, rating: Rating | null): Promise<WritingReply> {
    return this.request(`/writing-assistant/replies/${encodeURIComponent(replyId)}/rating`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ rating }),
    })
  }

  /** A new check of the student's understanding of the scope, with its first question. */
  startCheck(scope: Scope): Promise<ComprehensionCheck> {
    return this.request('/comprehension-checks', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(scope),
    })
  }

  /** The student's checks of exactly the scope, newest first. */
  checks(scope: Scope): Promise<ComprehensionCheck[]> {
    return this.request(`/comprehension-checks?${scopeQuery(scope)}`)
  }

  check(checkId: string): Promise<ComprehensionCheck> {
    return this.request(`/comprehension-checks/${encodeURIComponent(checkId)}`)
  }

  /** The answer to the question waiting, assessed, with the next question. */
  answerCheck(checkId: string, answer: string, spoken: boolean): Promise<ComprehensionCheck> {
    return this.request(`/comprehension-checks/${encodeURIComponent(checkId)}/answers`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ answer, spoken }),
    })
  }

  /** The check ended, with its verdict. */
  endCheck(checkId: string): Promise<ComprehensionCheck> {
    return this.request(`/comprehension-checks/${encodeURIComponent(checkId)}/end`, { method: 'POST' })
  }

  async deleteCheck(checkId: string): Promise<void> {
    await this.fetch(`/comprehension-checks/${encodeURIComponent(checkId)}`, { method: 'DELETE' })
  }

  transcriptionModels(): Promise<TranscriptionModels> {
    return this.request('/transcription-models')
  }

  /** What the student said, recorded, as text heard by the model; the app's own if null. */
  transcribe(recording: Blob, model: string | null): Promise<{ text: string; model: string }> {
    const form = new FormData()
    const extension = recording.type.includes('ogg') ? 'ogg' : recording.type.includes('mp4') ? 'mp4' : 'webm'
    form.append('recording', recording, `answer.${extension}`)
    if (model) form.append('model', model)
    return this.request('/transcriptions', { method: 'POST', body: form })
  }

  speechModels(): Promise<SpeechModels> {
    return this.request('/speech-models')
  }

  /** Starts making the student's audio of the material, following their instructions, read by the model. */
  makeAudio(courseId: string, documentId: string, instructions: string, model: string | null): Promise<MaterialAudio> {
    return this.request(`${this.materialPath(courseId, documentId)}/audio`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ instructions, model }),
    })
  }

  /** Starts making the audio anew, following the student's suggestions, read by the model. */
  improveAudio(
    courseId: string,
    documentId: string,
    suggestions: string,
    model: string | null,
  ): Promise<MaterialAudio> {
    return this.request(`${this.materialPath(courseId, documentId)}/audio/improvements`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ suggestions, model }),
    })
  }

  async deleteAudio(courseId: string, documentId: string): Promise<void> {
    await this.fetch(`${this.materialPath(courseId, documentId)}/audio`, { method: 'DELETE' })
  }

  async audioFile(courseId: string, documentId: string): Promise<DownloadedFile> {
    return downloaded(await this.fetch(`${this.materialPath(courseId, documentId)}/audio/file`))
  }

  async deleteNote(noteId: string): Promise<void> {
    await this.fetch(`/notes/${encodeURIComponent(noteId)}`, { method: 'DELETE' })
  }

  /** Asks the assistant, while reading `where`: a section of a material, or a topic. */
  ask(where: Scope, question: string): Promise<Turn> {
    return this.request('/assistant/requests', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ...where, question }),
    })
  }

  /** Asks the assistant as `ask` does, telling `onProgress` what it is doing and an answer's text as it is
   * written, piece by piece, until the reply is done (features/ask.feature). */
  async askStreamed(where: Scope, question: string, onProgress: (progress: Progress) => void): Promise<Turn> {
    const response = await this.fetch('/assistant/requests/stream', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'text/event-stream' },
      body: JSON.stringify({ ...where, question }),
    })
    if (!response.body) throw new ApiError(502, 'The assistant sent no reply')
    const reader = response.body.pipeThrough(new TextDecoderStream()).getReader()
    let buffered = ''
    for (;;) {
      const { done, value } = await reader.read()
      if (done) throw new ApiError(502, 'The reply stopped before it was done; try again')
      buffered += value
      // events are separated by a blank line, each one line "data: {json}"
      const events = buffered.split('\n\n')
      buffered = events.pop() ?? ''
      for (const event of events) {
        const data = event.split('\n').find((line) => line.startsWith('data: '))
        if (!data) continue
        const parsed = JSON.parse(data.slice('data: '.length)) as ReplyEvent
        if (parsed.type === 'turn') {
          void reader.cancel()
          return parsed.turn
        }
        if (parsed.type === 'error') {
          void reader.cancel()
          throw new ApiError(502, parsed.detail)
        }
        onProgress(parsed)
      }
    }
  }

  /** The conversation with the assistant on the material or the topic of `where`. */
  conversation(where: Scope): Promise<Conversation> {
    return this.request(`/assistant/conversation?${scopeQuery(where)}`)
  }

  /** The student's thumbs up or down of a reply of the assistant; null takes it back. */
  rate(turnId: string, rating: Rating | null): Promise<Turn> {
    return this.request(`/assistant/turns/${encodeURIComponent(turnId)}/rating`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ rating }),
    })
  }

  /** Forgets the conversation, so the next question starts a new one. */
  startAgain(where: Scope): Promise<Conversation> {
    return this.request(`/assistant/conversation?${scopeQuery(where)}`, { method: 'DELETE' })
  }

  takeQuiz(quizId: string, answers: (number | null)[]): Promise<Attempt> {
    return this.request(`/quizzes/${encodeURIComponent(quizId)}/attempts`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ answers }),
    })
  }

  attempts(quizId: string): Promise<Attempt[]> {
    return this.request(`/quizzes/${encodeURIComponent(quizId)}/attempts`)
  }

  /** The student's latest reviews, newest first. */
  reviewHistory(limit: number): Promise<ReviewRecord[]> {
    return this.request(`/reviews/history?limit=${limit}`)
  }

  /** Runs the Go program in a sandbox of its own. */
  /** Runs a student's program in a sandbox of its own: language is "go" or "python". */
  runProgram(language: string, source: string): Promise<ProgramRun> {
    return this.request(`/${language}/run`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ source }),
    })
  }

  /** All the cards the student reviews, due or not. */
  reviewCards(): Promise<ReviewCard[]> {
    return this.request('/reviews/cards')
  }

  /** The student's cards they have never reviewed, oldest first. */
  notReviewed(limit: number): Promise<ReviewCard[]> {
    return this.request(`/reviews/not-reviewed?limit=${limit}`)
  }

  /** The student's cards due for review, in all their courses. */
  reviews(): Promise<Due> {
    return this.request('/reviews')
  }

  review(cardId: string, remembered: Remembered): Promise<ReviewCard> {
    return this.request(`/reviews/${encodeURIComponent(cardId)}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ answer: remembered }),
    })
  }

  /** The uploaded file, or a converted material's original; the student's header can't go on a plain link, so it's
   * fetched. */
  async download(courseId: string, documentId: string): Promise<DownloadedFile> {
    return downloaded(await this.fetch(`${this.materialPath(courseId, documentId)}/file`))
  }

  /** A material converted from a PDF or an EPUB as it is now, as a PDF or an EPUB laid out anew. */
  /** The subject's material, topic by topic, and the student's flashcards of it, as a zip. */
  async downloadSubject(course: string, subject: string): Promise<DownloadedFile> {
    return downloaded(
      await this.fetch(`/courses/${encodeURIComponent(course)}/subjects/${encodeURIComponent(subject)}/zip`),
    )
  }

  private repositoryPath(course: string, subject: string): string {
    return `/courses/${encodeURIComponent(course)}/subjects/${encodeURIComponent(subject)}/repository`
  }

  /** The repository the student pushes the subject to, if any (features/subject_repository.feature). */
  repository(course: string, subject: string): Promise<SubjectRepository> {
    return this.request(this.repositoryPath(course, subject))
  }

  /** Connects the subject to a GitHub repository, with a token that may write to it. */
  connectRepository(course: string, subject: string, repository: string, token: string): Promise<SubjectRepository> {
    return this.request(this.repositoryPath(course, subject), {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ repository, token }),
    })
  }

  /** Forgets the subject's repository and its token; the repository is left as it is. */
  async disconnectRepository(course: string, subject: string): Promise<void> {
    await this.fetch(this.repositoryPath(course, subject), { method: 'DELETE' })
  }

  /** Pushes everything of the subject that is the student's own, in one commit. */
  pushRepository(course: string, subject: string): Promise<Pushed> {
    return this.request(`${this.repositoryPath(course, subject)}/push`, { method: 'POST' })
  }

  async export(courseId: string, documentId: string): Promise<DownloadedFile> {
    return downloaded(await this.fetch(`${this.materialPath(courseId, documentId)}/export`))
  }

  health(): Promise<Health> {
    return this.request('/health')
  }

  me(): Promise<Me> {
    return this.request('/me')
  }

  /** The app uses the key for the model provider from now on; it is never given back. */
  async giveKey(provider: string, key: string): Promise<void> {
    await this.fetch(`/keys/${encodeURIComponent(provider)}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ key }),
    })
  }

  /** Whether the app has each model provider's key. */
  keys(): Promise<KeyState[]> {
    return this.request('/keys')
  }

  /** The app has no key for the model provider from now on. Admins only, and not a key the app's settings give. */
  async removeKey(provider: string): Promise<void> {
    await this.fetch(`/keys/${encodeURIComponent(provider)}`, { method: 'DELETE' })
  }

  account(): Promise<Account> {
    return this.request('/account')
  }

  async changePassword(current: string, newPassword: string): Promise<void> {
    await this.fetch('/account/password', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ current, new: newPassword }),
    })
  }

  /** Cognito emails a code to the new email, which is used once it is confirmed with it */
  async changeEmail(email: string): Promise<void> {
    await this.fetch('/account/email', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email }),
    })
  }

  async confirmEmail(code: string): Promise<void> {
    await this.fetch('/account/email/confirm', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code }),
    })
  }

  usage(): Promise<Usage> {
    return this.request('/usage')
  }

  /** Every student's usage; only the app's admins can see it. */
  studentsUsage(): Promise<StudentUsage[]> {
    return this.request('/usage/students')
  }

  aiModel(): Promise<AIModel> {
    return this.request('/ai-model')
  }

  /** The AI answers with the model from now on; the provider's own if none is given. Admins only. */
  chooseAIModel(provider: string, model: string): Promise<AIModel> {
    return this.request('/ai-model', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ provider, model: model.trim() || null }),
    })
  }

  courses(): Promise<Course[]> {
    return this.request('/courses')
  }

  /** The course, by its name, and its title as the student typed it. */
  createCourse(name: string, title?: string): Promise<Course> {
    return this.request('/courses', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, title }),
    })
  }

  changeTitle(course: string, title: string): Promise<Course> {
    return this.request(`/courses/${encodeURIComponent(course)}/title`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title }),
    })
  }

  /** The course's subjects, also those without topics. */
  subjects(course: string): Promise<Subject[]> {
    return this.request(`/courses/${encodeURIComponent(course)}/subjects`)
  }

  /** A subject, before any of its topics; its id is made from its name. */
  createSubject(course: string, name: string, tools: string[] = []): Promise<Subject> {
    return this.request(`/courses/${encodeURIComponent(course)}/subjects`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, tools }),
    })
  }

  /** What can be attached to a subject. */
  tools(): Promise<Tool[]> {
    return this.request('/tools')
  }

  /** The subject has these tools from now on, and no others. Its course's owners only. */
  attachTools(course: string, subject: string, tools: string[]): Promise<Subject> {
    return this.request(`/courses/${encodeURIComponent(course)}/subjects/${encodeURIComponent(subject)}/tools`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ tools }),
    })
  }

  /** deletes a subject that has no topics */
  async deleteSubject(course: string, subject: string): Promise<void> {
    const [c, s] = [course, subject].map(encodeURIComponent)
    await this.fetch(`/courses/${c}/subjects/${s}`, { method: 'DELETE' })
  }

  topics(course: string): Promise<Topic[]> {
    return this.request(`/courses/${encodeURIComponent(course)}/topics`)
  }

  /** The topic, by the ids of it and its subject, and their names as the student typed them. */
  createTopic(
    course: string,
    subject: string,
    topic: string,
    subjectName?: string,
    topicName?: string,
  ): Promise<Topic> {
    return this.request(`/courses/${encodeURIComponent(course)}/topics`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ subject, topic, subject_name: subjectName, topic_name: topicName }),
    })
  }

  renameTopic(course: string, subject: string, topic: string, name: string): Promise<Topic> {
    const [c, s, t] = [course, subject, topic].map(encodeURIComponent)
    return this.request(`/courses/${c}/subjects/${s}/topics/${t}/name`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name }),
    })
  }

  /** Gives the subject the image as its logo, in place of the one it had; the subject. */
  setSubjectLogo(course: string, subject: string, file: File): Promise<Subject> {
    const [c, s] = [course, subject].map(encodeURIComponent)
    const form = new FormData()
    form.append('file', file)
    return this.request(`/courses/${c}/subjects/${s}/logo`, { method: 'PUT', body: form })
  }

  /** Takes the subject's logo away; the subject. */
  removeSubjectLogo(course: string, subject: string): Promise<Subject> {
    const [c, s] = [course, subject].map(encodeURIComponent)
    return this.request(`/courses/${c}/subjects/${s}/logo`, { method: 'DELETE' })
  }

  /** The subject's logo, of the version given, so a new one isn't taken for the old. */
  async subjectLogo(course: string, subject: string, version: string): Promise<Blob> {
    const [c, s] = [course, subject].map(encodeURIComponent)
    return (await this.fetch(`/courses/${c}/subjects/${s}/logo?v=${encodeURIComponent(version)}`)).blob()
  }

  /** Renames the subject; the course's topics. */
  renameSubject(course: string, subject: string, name: string): Promise<Topic[]> {
    const [c, s] = [course, subject].map(encodeURIComponent)
    return this.request(`/courses/${c}/subjects/${s}/name`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name }),
    })
  }

  /** The text of a Markdown or text material, to edit. */
  async materialText(courseId: string, documentId: string): Promise<string> {
    const body: { text: string } = await this.request(`${this.materialPath(courseId, documentId)}/text`)
    return body.text
  }

  /** Gives the material new text, which is processed again. */
  editMaterial(courseId: string, documentId: string, text: string): Promise<Upload> {
    return this.request(`${this.materialPath(courseId, documentId)}/text`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text }),
    })
  }

  /** the references of a Markdown material, and what each refers to */
  references(courseId: string, documentId: string): Promise<Reference[]> {
    return this.request(`${this.materialPath(courseId, documentId)}/references`)
  }

  /** the references of text not saved yet, e.g. one being written, and what each refers to */
  referencesIn(courseId: string, text: string): Promise<Reference[]> {
    return this.request(`/courses/${encodeURIComponent(courseId)}/references`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text }),
    })
  }

  /** each topic of the course with the materials it is mentioned in */
  mentions(course: string): Promise<TopicMentions[]> {
    return this.request(`/courses/${encodeURIComponent(course)}/mentions`)
  }

  materials(course: string): Promise<Material[]> {
    return this.request(`/courses/${encodeURIComponent(course)}/materials`)
  }

  private imagesPath(courseId: string, documentId: string): string {
    return `${this.materialPath(courseId, documentId)}/images`
  }

  /** the images a Markdown material refers to: those it has, and those still to be added */
  images(courseId: string, documentId: string): Promise<MaterialImages> {
    return this.request(this.imagesPath(courseId, documentId))
  }

  /** keeps an image with a material, under `path` or the path the material refers to by the image's file name */
  addImage(courseId: string, documentId: string, file: File, path?: string): Promise<MaterialImages> {
    const form = new FormData()
    form.append('file', file)
    if (path) form.append('path', path)
    return this.request(this.imagesPath(courseId, documentId), { method: 'POST', body: form })
  }

  async image(courseId: string, documentId: string, path: string): Promise<Blob> {
    const encoded = path.split('/').map(encodeURIComponent).join('/')
    return (await this.fetch(`${this.imagesPath(courseId, documentId)}/${encoded}`)).blob()
  }

  /** a Markdown material the student wrote in a topic; it's processed like an upload */
  writeMaterial(course: string, subject: string, topic: string, name: string, text: string): Promise<Upload> {
    const [c, s, t] = [course, subject, topic].map(encodeURIComponent)
    return this.request(`/courses/${c}/subjects/${s}/topics/${t}/materials`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, text }),
    })
  }

  upload(location: string, file: File): Promise<Upload> {
    const form = new FormData()
    form.append('location', location)
    form.append('file', file)
    return this.request('/materials', { method: 'POST', body: form })
  }

  /** makes a topic of each heading of the PDF, EPUB or Markdown file, in the background */
  makeLessons(course: string, subject: string, file: File): Promise<LessonImport> {
    const form = new FormData()
    form.append('file', file)
    const [c, s] = [course, subject].map(encodeURIComponent)
    return this.request(`/courses/${c}/subjects/${s}/lessons`, { method: 'POST', body: form })
  }

  /** the documents the subject's lessons were made from */
  originals(course: string, subject: string): Promise<Original[]> {
    const [c, s] = [course, subject].map(encodeURIComponent)
    return this.request(`/courses/${c}/subjects/${s}/originals`)
  }

  lessonImport(importId: string): Promise<LessonImport> {
    return this.request(`/lesson-imports/${encodeURIComponent(importId)}`)
  }

  uploadStatus(jobId: string): Promise<IngestJob> {
    return this.request(`/uploads/${encodeURIComponent(jobId)}`)
  }

  deleteMaterial(material: Material): Promise<Material> {
    const path = [material.course, material.subject, material.topic, material.filename].map(encodeURIComponent)
    return this.request(`/courses/${path[0]}/materials/${path.slice(1).join('/')}`, { method: 'DELETE' })
  }

  /** puts the topic's material in the order it's meant to be read; returns it in that order */
  orderMaterials(course: string, subject: string, topic: string, filenames: string[]): Promise<Material[]> {
    const [c, s, t] = [course, subject, topic].map(encodeURIComponent)
    return this.request(`/courses/${c}/subjects/${s}/topics/${t}/material-order`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ materials: filenames }),
    })
  }

  /** the materials before and after this one in its subject */
  neighbours(courseId: string, documentId: string): Promise<Neighbours> {
    return this.request(`${this.materialPath(courseId, documentId)}/neighbours`)
  }

  /** new material the AI writes from the materials; it isn't saved until the student saves it */
  generate(
    courseId: string,
    documents: string[],
    kind: GeneratedKind | null,
    instructions: string,
  ): Promise<Generated> {
    return this.request(`/courses/${encodeURIComponent(courseId)}/generated`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ documents, kind, instructions }),
    })
  }

  /** deletes the topic with all of its material */
  async deleteTopic(course: string, subject: string, topic: string): Promise<void> {
    const [c, s, t] = [course, subject, topic].map(encodeURIComponent)
    await this.fetch(`/courses/${c}/subjects/${s}/topics/${t}`, { method: 'DELETE' })
  }

  /** puts the subject's topics in the order they're meant to be read; returns the course's topics */
  orderTopics(course: string, subject: string, topics: string[]): Promise<Topic[]> {
    return this.request(`/courses/${encodeURIComponent(course)}/subjects/${encodeURIComponent(subject)}/topic-order`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ topics }),
    })
  }

  async deleteCourse(course: string): Promise<void> {
    await this.fetch(`/courses/${encodeURIComponent(course)}`, { method: 'DELETE' })
  }

  // papers

  collections(): Promise<Collection[]> {
    return this.request('/papers/collections')
  }

  createCollection(name: string, title: string): Promise<Collection> {
    return this.request('/papers/collections', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, title }),
    })
  }

  private collectionPath(collectionId: string): string {
    return `/papers/collections/${encodeURIComponent(collectionId)}`
  }

  collection(collectionId: string): Promise<Collection> {
    return this.request(this.collectionPath(collectionId))
  }

  changeCollectionTitle(collectionId: string, title: string): Promise<Collection> {
    return this.request(`${this.collectionPath(collectionId)}/title`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title }),
    })
  }

  async deleteCollection(collectionId: string): Promise<void> {
    await this.fetch(this.collectionPath(collectionId), { method: 'DELETE' })
  }

  collectionMembers(collectionId: string): Promise<Member[]> {
    return this.request(`${this.collectionPath(collectionId)}/members`)
  }

  shareCollection(collectionId: string, student: string, role: Role): Promise<Member[]> {
    return this.request(`${this.collectionPath(collectionId)}/members`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ student, role }),
    })
  }

  unshareCollection(collectionId: string, student: string): Promise<Member[]> {
    return this.request(`${this.collectionPath(collectionId)}/members/${encodeURIComponent(student)}`, {
      method: 'DELETE',
    })
  }

  /** the collection's papers, by their titles */
  papers(collectionId: string): Promise<Paper[]> {
    return this.request(`${this.collectionPath(collectionId)}/papers`)
  }

  paper(collectionId: string, documentId: string): Promise<Paper> {
    return this.request(`${this.collectionPath(collectionId)}/papers/${encodeURIComponent(documentId)}`)
  }

  /** adds a paper, processed in the background as material is */
  uploadPaper(collectionId: string, file: File): Promise<Upload> {
    const form = new FormData()
    form.append('file', file)
    return this.request(`${this.collectionPath(collectionId)}/papers`, { method: 'POST', body: form })
  }

  describePaper(collectionId: string, documentId: string, details: PaperDetails): Promise<Paper> {
    return this.request(`${this.collectionPath(collectionId)}/papers/${encodeURIComponent(documentId)}/details`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(details),
    })
  }

  deletePaper(collectionId: string, documentId: string): Promise<Paper> {
    return this.request(`${this.collectionPath(collectionId)}/papers/${encodeURIComponent(documentId)}`, {
      method: 'DELETE',
    })
  }

  // members

  members(course: string): Promise<Member[]> {
    return this.request(`/courses/${encodeURIComponent(course)}/members`)
  }

  share(course: string, student: string, role: Role): Promise<Member[]> {
    return this.request(`/courses/${encodeURIComponent(course)}/members`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ student, role }),
    })
  }

  unshare(course: string, student: string): Promise<Member[]> {
    return this.request(`/courses/${encodeURIComponent(course)}/members/${encodeURIComponent(student)}`, {
      method: 'DELETE',
    })
  }
}

/** Waits until the lessons have been made, or making them has failed. */
export async function waitForLessons(api: StudyApi, importId: string, intervalMs = 1000): Promise<LessonImport> {
  for (;;) {
    const made = await api.lessonImport(importId)
    if (made.status === 'completed' || made.status === 'failed') return made
    await new Promise((resolve) => setTimeout(resolve, intervalMs))
  }
}

/** Waits until the upload has been processed, or has failed. */
export async function waitForUpload(api: StudyApi, jobId: string, intervalMs = 1000): Promise<IngestJob> {
  for (;;) {
    const job = await api.uploadStatus(jobId)
    if (job.status === 'completed' || job.status === 'failed') return job
    await new Promise((resolve) => setTimeout(resolve, intervalMs))
  }
}
