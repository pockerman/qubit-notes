import { useEffect, useState } from 'react'
import type { StudyApi, Subject } from '../api'

type Props = {
  api: StudyApi
  course: string
  subject: Subject
  // how it is shown: small beside the subject in its course, large on its own page
  size?: 'small' | 'large'
}

/** A subject's logo, if it has one (features/subject_logos.feature). It's fetched as the student, since a plain
 * <img src> can't say who they are; its version is part of what's fetched, so a new logo is shown, not the old. */
export function SubjectLogo({ api, course, subject, size = 'small' }: Props) {
  const [url, setUrl] = useState<string | null>(null)
  const version = subject.logo

  useEffect(() => {
    if (!version) return
    let objectUrl: string | null = null
    let cancelled = false
    api.subjectLogo(course, subject.subject, version).then(
      (blob) => {
        if (cancelled) return
        objectUrl = URL.createObjectURL(blob)
        setUrl(objectUrl)
      },
      // a logo that can't be had is not shown; the subject is still known by its name
      () => undefined,
    )
    return () => {
      cancelled = true
      setUrl(null)
      if (objectUrl) URL.revokeObjectURL(objectUrl)
    }
  }, [api, course, subject.subject, version])

  if (!version || !url) return null
  return <img className={`subject-logo ${size}`} src={url} alt={`The logo of ${subject.name}`} />
}
