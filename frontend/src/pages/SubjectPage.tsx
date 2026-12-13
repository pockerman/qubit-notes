import { useCallback, useEffect, useRef, useState } from 'react'
import type { Course, Material, Original, StudyApi, Subject, SubjectProgress, Topic } from '../api'
import { ComprehensionPanel } from '../components/ComprehensionPanel'
import { LessonsForm } from '../components/LessonsForm'
import { NewTopicForm } from '../components/NewTopicForm'
import { Originals } from '../components/Originals'
import { RenameForm } from '../components/RenameForm'
import { RepositoryPanel } from '../components/RepositoryPanel'
import { namesOf } from '../names'
import { ToolChoice } from '../components/ToolChoice'
import { href, navigate } from '../router'
import { topicStatus } from '../status'
import { Icon } from '../components/Icon'
import { SubjectLogo } from '../components/SubjectLogo'
import { IMAGE_ACCEPT } from '../images'

// what `renaming` is when it's the subject being renamed: no topic id has a space
const SUBJECT = 'the subject'

/** A subject: its topics, in the order they're meant to be read, each with its status; a topic's material is on its
 * own page. */
export function SubjectPage({ api, courseId, subject }: { api: StudyApi; courseId: string; subject: string }) {
  const [course, setCourse] = useState<Course | null | undefined>(undefined)
  const [materials, setMaterials] = useState<Material[]>([])
  // how much of the subject's material the student has finished
  const [progress, setProgress] = useState<SubjectProgress | null>(null)
  // where the owners choose an image for the subject's logo
  const logoPicker = useRef<HTMLInputElement>(null)
  const [topics, setTopics] = useState<Topic[]>([])
  const [subjects, setSubjects] = useState<Subject[] | null>(null)
  // the documents its lessons were made from
  const [originals, setOriginals] = useState<Original[]>([])
  // the topic being deleted, once its owner has asked to
  const [deletingTopic, setDeletingTopic] = useState<string | null>(null)
  const [addingTopic, setAddingTopic] = useState(false)
  const [makingLessons, setMakingLessons] = useState(false)
  // the subject's tools are shown only when asked for
  const [choosingTools, setChoosingTools] = useState(false)
  // the GitHub repository the student pushes the subject to, shown when asked for
  const [showingRepository, setShowingRepository] = useState(false)
  // while the zip of the subject is being made
  const [zipping, setZipping] = useState(false)
  // the comprehension assistant, on the whole subject
  const [checking, setChecking] = useState(false)
  // e.g. how many lessons were just made
  const [notice, setNotice] = useState<string | null>(null)
  // what is being renamed: the subject (SUBJECT) or one of its topics
  const [renaming, setRenaming] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    api.courses().then(
      (courses) => setCourse(courses.find((c) => c.id === courseId) ?? null),
      (e: Error) => setError(e.message),
    )
  }, [api, courseId])

  const load = useCallback(() => {
    if (!course) return
    Promise.all([
      api.materials(course.name),
      api.topics(course.name),
      api.subjects(course.name),
      api.originals(course.name, subject),
      api.subjectProgress(course.id, subject),
    ]).then(
      ([m, t, s, o, p]) => {
        setMaterials(m.filter((material) => material.subject === subject))
        setTopics(t)
        setSubjects(s)
        setOriginals(o)
        setProgress(p)
      },
      (e: Error) => setError(e.message),
    )
  }, [api, course, subject])

  useEffect(load, [load])

  // material being processed is shown as ready once it is
  const processing = materials.some((m) => m.status === 'pending' || m.status === 'running')
  useEffect(() => {
    if (!processing) return
    const timer = setInterval(load, 1500)
    return () => clearInterval(timer)
  }, [processing, load])

  if (course === undefined || (course && subjects === null && !error)) return <p className="note">Opening…</p>
  if (course === null) {
    return (
      <p role="alert" className="error">
        There's no such course. <a href={href({ page: 'courses' })}>Back to my courses</a>
      </p>
    )
  }
  const found = subjects?.find((s) => s.subject === subject)
  if (!found) {
    return (
      <p role="alert" className="error">
        {error ?? `${course.title} has no such subject.`}{' '}
        <a href={href({ page: 'course', courseId })}>Back to {course.title}</a>
      </p>
    )
  }

  const isOwner = course.role === 'owner'
  const names = namesOf(topics)
  const subjectName = found.name
  // the subject has text to question the student on
  const ready = materials.some((m) => m.subject === subject && m.kind === 'text' && m.status === 'completed')
  // the subject's topics, in their order, each with its materials
  const of: [string, Material[]][] = topics
    .filter((t) => t.subject === subject)
    .map((t) => [t.topic, materials.filter((m) => m.topic === t.topic)])

  // moves a topic one place up (-1) or down (+1) among the subject's topics
  async function move(order: string[], index: number, by: -1 | 1) {
    if (!course) return
    ;[order[index], order[index + by]] = [order[index + by], order[index]]
    try {
      setTopics(await api.orderTopics(course.name, subject, order))
    } catch (e) {
      setError((e as Error).message)
    }
  }

  async function deleteTopic(topic: string) {
    if (!course) return
    setDeletingTopic(null)
    try {
      await api.deleteTopic(course.name, subject, topic)
      load()
    } catch (e) {
      setError((e as Error).message)
    }
  }

  async function renameTopic(topic: string, name: string) {
    if (!course) return
    await api.renameTopic(course.name, subject, topic, name)
    setRenaming(null)
    load()
  }

  async function renameSubject(name: string) {
    if (!course) return
    setTopics(await api.renameSubject(course.name, subject, name))
    setRenaming(null)
    load()
  }

  async function attachTools(tools: string[]) {
    if (!course) return
    setError(null)
    // shown at once; put back by loading again if it fails
    setSubjects((all) => all?.map((s) => (s.subject === subject ? { ...s, tools } : s)) ?? all)
    try {
      await api.attachTools(course.name, subject, tools)
    } catch (e) {
      setError((e as Error).message)
      load()
    }
  }

  async function setLogo(file: File | undefined) {
    if (!course || !file) return
    setError(null)
    try {
      const changed = await api.setSubjectLogo(course.name, subject, file)
      setSubjects((all) => all?.map((s) => (s.subject === subject ? changed : s)) ?? all)
    } catch (e) {
      setError((e as Error).message)
    }
  }

  async function removeLogo() {
    if (!course) return
    setError(null)
    try {
      const changed = await api.removeSubjectLogo(course.name, subject)
      setSubjects((all) => all?.map((s) => (s.subject === subject ? changed : s)) ?? all)
    } catch (e) {
      setError((e as Error).message)
    }
  }

  async function deleteSubject() {
    if (!course) return
    try {
      await api.deleteSubject(course.name, subject)
      navigate({ page: 'course', courseId })
    } catch (e) {
      setError((e as Error).message)
    }
  }

  async function downloadZip() {
    if (!course) return
    setZipping(true)
    try {
      const file = await api.downloadSubject(course.name, subject)
      const url = URL.createObjectURL(file.blob)
      const link = document.createElement('a')
      link.href = url
      link.download = file.filename ?? `${subjectName}.zip`
      link.click()
      URL.revokeObjectURL(url)
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setZipping(false)
    }
  }

  return (
    <section className="subject-page" aria-labelledby="subject-title">
      <header className="page-header">
        <a className="button secondary back" href={href({ page: 'course', courseId })}>
          ← Back to {course.title}
        </a>
        <div className="title-row">
          <SubjectLogo api={api} course={course.name} subject={found} size="large" />
          <h2 id="subject-title">{subjectName}</h2>
          {isOwner && (
            <button
              type="button"
              className="secondary"
              aria-label={`Rename ${subjectName}`}
              onClick={() => setRenaming(renaming === SUBJECT ? null : SUBJECT)}
            >
              <Icon name="rename" />
              Rename
            </button>
          )}
          <button type="button" className="secondary" disabled={zipping} onClick={downloadZip}>
            <Icon name="download" />
            {zipping ? 'Preparing the zip…' : 'Download as zip'}
          </button>
          <button
            type="button"
            className="secondary"
            aria-label={`The repository of ${subjectName}`}
            aria-expanded={showingRepository}
            onClick={() => setShowingRepository(!showingRepository)}
          >
            <Icon name="repository" />
            Repository
          </button>
          {ready && (
            <button type="button" aria-pressed={checking} onClick={() => setChecking(!checking)}>
              Check understanding
            </button>
          )}
        </div>
        {progress && <SubjectProgressBar progress={progress} subjectName={subjectName} />}
        {renaming === SUBJECT && (
          <RenameForm name={subjectName} onRename={renameSubject} onCancel={() => setRenaming(null)} />
        )}
        {isOwner && (
          <div className="actions page-actions">
            <button
              type="button"
              className="secondary"
              aria-label={`Add a topic to ${subjectName}`}
              onClick={() => setAddingTopic(!addingTopic)}
            >
              <Icon name="newTopic" />
              Add topic
            </button>
            <button
              type="button"
              className="secondary"
              aria-label={`Make lessons in ${subjectName} from a document`}
              onClick={() => setMakingLessons(!makingLessons)}
            >
              <Icon name="lessons" />
              Make lessons from a document
            </button>
            <button
              type="button"
              className="secondary"
              aria-label={`The tools of ${subjectName}`}
              aria-expanded={choosingTools}
              onClick={() => setChoosingTools(!choosingTools)}
            >
              <Icon name="code" />
              Tools
            </button>
            <button
              type="button"
              className="secondary"
              aria-label={found.logo ? `Change the logo of ${subjectName}` : `Add a logo to ${subjectName}`}
              onClick={() => logoPicker.current?.click()}
            >
              <Icon name="image" />
              {found.logo ? 'Change logo' : 'Add logo'}
            </button>
            <input
              ref={logoPicker}
              type="file"
              accept={IMAGE_ACCEPT}
              hidden
              aria-label={`The logo of ${subjectName}`}
              onChange={(e) => {
                void setLogo(e.target.files?.[0])
                e.target.value = ''
              }}
            />
            {found.logo && (
              <button
                type="button"
                className="secondary"
                aria-label={`Remove the logo of ${subjectName}`}
                onClick={removeLogo}
              >
                Remove logo
              </button>
            )}
            {of.length === 0 && (
              <button
                type="button"
                className="secondary danger"
                aria-label={`Delete ${subjectName}`}
                onClick={deleteSubject}
              >
                <Icon name="delete" />
                Delete
              </button>
            )}
          </div>
        )}
      </header>

      {isOwner && choosingTools && (
        <ToolChoice api={api} chosen={found.tools} onChange={attachTools} onClose={() => setChoosingTools(false)} />
      )}

      {showingRepository && (
        <RepositoryPanel
          key={`${courseId}/${subject}`}
          api={api}
          course={course.name}
          subject={subject}
          subjectName={subjectName}
          onClose={() => setShowingRepository(false)}
        />
      )}

      {error && (
        <p role="alert" className="error">
          {error}
        </p>
      )}

      {notice && (
        <p role="status" className="note">
          {notice}
        </p>
      )}

      {makingLessons && (
        <LessonsForm
          api={api}
          course={course}
          subject={subject}
          subjectName={subjectName}
          onMade={(count) => {
            setMakingLessons(false)
            setNotice(`Made ${count === 1 ? '1 lesson' : `${count} lessons`}.`)
            load()
          }}
        />
      )}

      {addingTopic && (
        <NewTopicForm
          api={api}
          course={course}
          inSubject={subject}
          inSubjectName={subjectName}
          onCreated={() => {
            setAddingTopic(false)
            load()
          }}
          onClose={() => setAddingTopic(false)}
        />
      )}

      {of.length === 0 && <p className="note">No topics yet</p>}
      <div className={checking ? 'topic-body with-assistant' : 'topic-body'}>
        <div>
          <ol className="topics" aria-label={`Topics of ${subjectName}`}>
            {of.map(([topic, items], index) => {
              const status = topicStatus(items)
              const name = names.topic(subject, topic)
              return (
                <li key={topic}>
                  <section className="topic" aria-label={`${subjectName} › ${name}`}>
                    <header className="topic-header">
                      <h4>
                        <a href={href({ page: 'topic', courseId, subject, topic })}>{name}</a>
                        {progress &&
                          items.length > 0 &&
                          items.every((m) => progress.finished_documents.includes(m.document_id)) && (
                            <span className="badge good topic-finished">✓ Finished</span>
                          )}
                      </h4>
                      <span className={`badge ${status.bad ? 'bad' : ''}`} aria-label={`Status of ${name}`}>
                        {status.label}
                      </span>
                      {isOwner && (
                        <span className="topic-actions">
                          {of.length > 1 && (
                            <>
                              <button
                                type="button"
                                className="secondary"
                                aria-label={`Move ${name} up`}
                                disabled={index === 0}
                                onClick={() =>
                                  move(
                                    of.map(([t]) => t),
                                    index,
                                    -1,
                                  )
                                }
                              >
                                ↑
                              </button>
                              <button
                                type="button"
                                className="secondary"
                                aria-label={`Move ${name} down`}
                                disabled={index === of.length - 1}
                                onClick={() =>
                                  move(
                                    of.map(([t]) => t),
                                    index,
                                    1,
                                  )
                                }
                              >
                                ↓
                              </button>
                            </>
                          )}
                          <button
                            type="button"
                            className="secondary"
                            aria-label={`Rename ${name}`}
                            onClick={() => setRenaming(renaming === topic ? null : topic)}
                          >
                            <Icon name="rename" />
                            Rename
                          </button>
                          <button
                            type="button"
                            className="secondary danger"
                            aria-label={`Delete ${name}`}
                            onClick={() => setDeletingTopic(topic)}
                          >
                            <Icon name="delete" />
                            Delete
                          </button>
                        </span>
                      )}
                    </header>
                    {renaming === topic && (
                      <RenameForm
                        name={name}
                        onRename={(newName) => renameTopic(topic, newName)}
                        onCancel={() => setRenaming(null)}
                      />
                    )}
                    {deletingTopic === topic && (
                      <div className="card confirm" role="alertdialog" aria-label={`Delete the topic ${name}`}>
                        <p>
                          {items.length === 0
                            ? `Delete ${name}? It has no material.`
                            : `Delete ${name} and its ${items.length === 1 ? 'material' : `${items.length} materials`}? ` +
                              'Their notes, summaries, quizzes, flashcards and conversations go for every member, and ' +
                              'this cannot be undone.'}
                        </p>
                        <div className="actions">
                          <button type="button" className="danger" onClick={() => deleteTopic(topic)}>
                            Yes, delete {name}
                          </button>
                          <button type="button" className="secondary" onClick={() => setDeletingTopic(null)}>
                            Cancel
                          </button>
                        </div>
                      </div>
                    )}
                  </section>
                </li>
              )
            })}
          </ol>

          <Originals api={api} courseId={courseId} originals={originals} />
        </div>
        {checking && (
          <ComprehensionPanel
            key={`${courseId}/${subject}`}
            api={api}
            of={[{ label: 'the whole subject', scope: { course_id: courseId, subject } }]}
            label={subjectName}
            onClose={() => setChecking(false)}
          />
        )}
      </div>
    </section>
  )
}

/** How much of the subject's material the student has finished, as a bar (features/finishing_material.feature). */
function SubjectProgressBar({ progress, subjectName }: { progress: SubjectProgress; subjectName: string }) {
  const { percent, finished, materials } = progress
  return (
    <div className="subject-progress">
      <div
        className="progress-track"
        role="progressbar"
        aria-label={`Your progress in ${subjectName}`}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={percent}
      >
        <div className="progress-fill" style={{ width: `${percent}%` }} />
      </div>
      <p className="progress-text">
        <strong>{percent}%</strong> · {finished} of {materials} {materials === 1 ? 'material' : 'materials'} finished
      </p>
    </div>
  )
}
