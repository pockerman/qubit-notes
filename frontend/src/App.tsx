import { useEffect, useMemo, useState } from 'react'
import { authConfig, StudyApi, type Collection, type Course, type Paper } from './api'
import {
  cognitoIdentity,
  cognitoTokens,
  nameIdentity,
  startCognitoSignIn,
  storedStudent,
  type AuthConfig,
  type Identity,
} from './auth'
import { LogoMark } from './components/Logo'
import { NavigationMenu } from './components/NavigationMenu'
import { PlatformStatus } from './components/PlatformStatus'
import { Reader } from './components/Reader'
import { SignIn } from './components/SignIn'
import { AddMaterialPage } from './pages/AddMaterialPage'
import { CollectionMembersPage, CollectionPage } from './pages/CollectionPage'
import { CoursePage } from './pages/CoursePage'
import { CoursesPage } from './pages/CoursesPage'
import { GeneratePage } from './pages/GeneratePage'
import { MembersPage } from './pages/MembersPage'
import { PapersPage } from './pages/PapersPage'
import { ReviewsPage } from './pages/ReviewsPage'
import { AccountPage } from './pages/AccountPage'
import { SettingsPage } from './pages/SettingsPage'
import { UsagePage } from './pages/UsagePage'
import { SubjectPage } from './pages/SubjectPage'
import { TopicPage } from './pages/TopicPage'
import { WriteMaterialPage } from './pages/WriteMaterialPage'
import { href, navigate, useRoute } from './router'

// who is signed in when the app opens: started once, as React may run an effect twice
let opening: Promise<{ config: AuthConfig; identity: Identity | null }> | null = null

function openSession(onSignOut: () => void) {
  opening ??= authConfig().then(async (config) => {
    if (config.auth === 'name') {
      const student = storedStudent()
      return { config, identity: student ? nameIdentity(student, onSignOut) : null }
    }
    const tokens = await cognitoTokens(config.cognito)
    if (!tokens) await startCognitoSignIn(config.cognito)
    return { config, identity: tokens ? cognitoIdentity(config.cognito, tokens) : null }
  })
  return opening
}

type MaterialPageProps = { api: StudyApi; courseId: string; documentId: string; section?: number }

/** A material opened for reading, at a section if one is given, with whether the student may edit it. */
function MaterialPage({ api, courseId, documentId, section }: MaterialPageProps) {
  const [course, setCourse] = useState<Course | null>(null)
  useEffect(() => {
    api.courses().then((courses) => setCourse(courses.find((c) => c.id === courseId) ?? null))
  }, [api, courseId])
  return (
    <Reader
      api={api}
      courseId={courseId}
      documentId={documentId}
      section={section}
      canEdit={course?.role === 'owner'}
      onClose={(material) =>
        navigate(
          material
            ? { page: 'topic', courseId, subject: material.subject, topic: material.topic }
            : { page: 'course', courseId },
        )
      }
    />
  )
}

type PaperPageProps = { api: StudyApi; collectionId: string; documentId: string; section?: number }

/** A paper opened for reading, by its title in its collection, with whether the student may edit it. */
function PaperPage({ api, collectionId, documentId, section }: PaperPageProps) {
  const [collection, setCollection] = useState<Collection | null>(null)
  const [paper, setPaper] = useState<Paper | null>(null)
  useEffect(() => {
    api.collection(collectionId).then(setCollection, () => setCollection(null))
    api.paper(collectionId, documentId).then(setPaper, () => setPaper(null))
  }, [api, collectionId, documentId])
  return (
    <Reader
      api={api}
      courseId={collectionId}
      documentId={documentId}
      section={section}
      canEdit={collection?.role === 'owner'}
      paper={{ title: paper?.details.title ?? '', collection: collection?.title ?? '' }}
      onClose={() => navigate({ page: 'collection', collectionId })}
    />
  )
}

function Pages({ api }: { api: StudyApi }) {
  const route = useRoute()
  switch (route.page) {
    case 'courses':
      return <CoursesPage api={api} />
    case 'reviews':
      return <ReviewsPage key={href(route)} api={api} scope={route.scope} />
    case 'settings':
      if (route.view === 'account') return <AccountPage api={api} />
      return route.view === 'usage' ? <UsagePage api={api} /> : <SettingsPage api={api} />
    case 'course':
      return <CoursePage key={route.courseId} api={api} courseId={route.courseId} />
    case 'subject':
      return (
        <SubjectPage
          key={`${route.courseId}/${route.subject}`}
          api={api}
          courseId={route.courseId}
          subject={route.subject}
        />
      )
    case 'add':
      return <AddMaterialPage api={api} courseId={route.courseId} subject={route.subject} topic={route.topic} />
    case 'write':
      return <WriteMaterialPage api={api} courseId={route.courseId} subject={route.subject} topic={route.topic} />
    case 'generate':
      return <GeneratePage api={api} courseId={route.courseId} subject={route.subject} topic={route.topic} />
    case 'members':
      return <MembersPage key={route.courseId} api={api} courseId={route.courseId} />
    case 'material':
      return (
        <MaterialPage
          key={`${route.documentId}:${route.section ?? ''}`}
          api={api}
          courseId={route.courseId}
          documentId={route.documentId}
          section={route.section}
        />
      )
    case 'papers':
      return <PapersPage api={api} />
    case 'collection':
      return <CollectionPage key={route.collectionId} api={api} collectionId={route.collectionId} />
    case 'collection-members':
      return <CollectionMembersPage key={route.collectionId} api={api} collectionId={route.collectionId} />
    case 'paper':
      return (
        <PaperPage
          key={`${route.documentId}:${route.section ?? ''}`}
          api={api}
          collectionId={route.collectionId}
          documentId={route.documentId}
          section={route.section}
        />
      )
    case 'topic':
      return (
        <TopicPage
          key={`${route.courseId}/${route.subject}/${route.topic}`}
          api={api}
          courseId={route.courseId}
          subject={route.subject}
          topic={route.topic}
        />
      )
  }
}

export default function App() {
  const [config, setConfig] = useState<AuthConfig | null>(null)
  const [identity, setIdentity] = useState<Identity | null>(null)
  const [error, setError] = useState<string | null>(null)
  const api = useMemo(() => (identity ? new StudyApi(identity) : null), [identity])

  useEffect(() => {
    openSession(() => setIdentity(null)).then(
      (opened) => {
        setConfig(opened.config)
        setIdentity(opened.identity)
      },
      (e: Error) => setError(e.message),
    )
  }, [])

  function signIn(name: string) {
    setIdentity(nameIdentity(name, () => setIdentity(null)))
    navigate({ page: 'courses' })
  }

  function signOut() {
    identity?.signOut()
    navigate({ page: 'courses' })
  }

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">
          <h1>
            <a href={href({ page: 'courses' })}>
              <LogoMark />
              <span className="wordmark">
                Qubit <span>Notes</span>
              </span>
            </a>
          </h1>
          {api && <PlatformStatus api={api} />}
        </div>
        {api && (
          <nav className="session" aria-label="Session">
            <NavigationMenu student={api.student} onSignOut={signOut} />
          </nav>
        )}
      </header>
      <main>
        {api ? (
          <Pages key={api.student} api={api} />
        ) : error ? (
          <p role="alert" className="error">
            {error}
          </p>
        ) : config?.auth === 'name' ? (
          <SignIn onSignIn={signIn} />
        ) : (
          <p className="note">Signing in…</p>
        )}
      </main>
    </div>
  )
}
