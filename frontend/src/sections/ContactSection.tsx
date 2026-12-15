import { useState } from 'react'
import type { FormEvent } from 'react'
import {
  getErrorMessage,
  getErrorStatus,
  getFieldErrors,
  getRetryAfterSeconds,
} from '../api/client'
import { sendContactMessage } from '../api/portfolio'
import { Section } from '../components/Section'
import { socialLinks } from '../config/profile'

const EMPTY_FORM = { name: '', email: '', subject: '', message: '' }

const MESSAGE_MIN = 10
const MESSAGE_MAX = 5000

type FormValues = typeof EMPTY_FORM
type FormErrors = Partial<Record<keyof FormValues, string>>
type Status = 'idle' | 'sending' | 'sent' | 'error'

/** The same rules the API checks, so a typo is caught before the request. */
function validate(values: FormValues): FormErrors {
  const errors: FormErrors = {}
  const name = values.name.trim()
  const email = values.email.trim()
  const subject = values.subject.trim()
  const message = values.message.trim()

  if (!name) errors.name = 'Please enter your name.'
  else if (name.length > 150) errors.name = 'Use 150 characters or fewer.'

  if (!email) errors.email = 'Please enter your email address.'
  else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) errors.email = 'Enter a valid email address.'

  if (subject.length > 200) errors.subject = 'Use 200 characters or fewer.'

  if (!message) errors.message = 'Please write a message.'
  else if (message.length < MESSAGE_MIN) errors.message = `Write at least ${MESSAGE_MIN} characters.`
  else if (message.length > MESSAGE_MAX) errors.message = `Use ${MESSAGE_MAX} characters or fewer.`

  return errors
}

/** The contact form. It posts to Django and handles each error case. */
export function ContactSection() {
  const [values, setValues] = useState<FormValues>(EMPTY_FORM)
  const [errors, setErrors] = useState<FormErrors>({})
  const [status, setStatus] = useState<Status>('idle')
  const [formError, setFormError] = useState<string | null>(null)

  function update<K extends keyof FormValues>(field: K, value: string) {
    setValues((current) => ({ ...current, [field]: value }))
    setErrors((current) => ({ ...current, [field]: undefined }))
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setFormError(null)

    const nextErrors = validate(values)
    setErrors(nextErrors)
    if (Object.keys(nextErrors).length > 0) {
      setStatus('idle')
      return
    }

    setStatus('sending')
    try {
      await sendContactMessage({
        name: values.name.trim(),
        email: values.email.trim(),
        subject: values.subject.trim(),
        message: values.message.trim(),
      })
      setValues(EMPTY_FORM)
      setStatus('sent')
    } catch (error: unknown) {
      const httpStatus = getErrorStatus(error)
      setStatus('error')

      if (httpStatus === 429) {
        const wait = getRetryAfterSeconds(error)
        const minutes = wait ? Math.max(1, Math.ceil(wait / 60)) : null
        setFormError(
          minutes
            ? `You have sent too many messages. Try again in about ${minutes} minute${minutes === 1 ? '' : 's'}.`
            : 'You have sent too many messages. Try again later.',
        )
      } else if (httpStatus === 400) {
        const fieldErrors = getFieldErrors(error)
        const mapped: FormErrors = {}
        for (const field of Object.keys(EMPTY_FORM) as (keyof FormValues)[]) {
          if (fieldErrors[field]) mapped[field] = fieldErrors[field]
        }
        setErrors(mapped)
        setFormError(
          Object.keys(mapped).length > 0
            ? 'Please check the highlighted fields.'
            : getErrorMessage(error),
        )
      } else {
        setFormError(getErrorMessage(error))
      }
    }
  }

  const fieldClass = (field: keyof FormValues) =>
    `field ${errors[field] ? 'border-red-500 dark:border-red-400' : ''}`

  return (
    <Section
      id="contact"
      index="06"
      title="Contact"
      description="Have a role, a project, or a question? Send a message and it will be saved so I can reply by email."
    >
      <div className="grid gap-10 lg:grid-cols-[1.2fr_1fr] lg:gap-16">
        <form onSubmit={handleSubmit} noValidate className="space-y-5">
          <div className="grid gap-5 sm:grid-cols-2">
            <div>
              <label htmlFor="name" className="mb-1.5 block text-sm font-medium text-ink">
                Name
              </label>
              <input
                id="name"
                name="name"
                type="text"
                autoComplete="name"
                maxLength={150}
                required
                value={values.name}
                onChange={(event) => update('name', event.target.value)}
                aria-invalid={Boolean(errors.name)}
                aria-describedby={errors.name ? 'name-error' : undefined}
                className={fieldClass('name')}
              />
              {errors.name ? (
                <p id="name-error" className="mt-1.5 text-xs text-red-600 dark:text-red-400">
                  {errors.name}
                </p>
              ) : null}
            </div>

            <div>
              <label htmlFor="email" className="mb-1.5 block text-sm font-medium text-ink">
                Email
              </label>
              <input
                id="email"
                name="email"
                type="email"
                autoComplete="email"
                maxLength={254}
                required
                value={values.email}
                onChange={(event) => update('email', event.target.value)}
                aria-invalid={Boolean(errors.email)}
                aria-describedby={errors.email ? 'email-error' : undefined}
                className={fieldClass('email')}
              />
              {errors.email ? (
                <p id="email-error" className="mt-1.5 text-xs text-red-600 dark:text-red-400">
                  {errors.email}
                </p>
              ) : null}
            </div>
          </div>

          <div>
            <label htmlFor="subject" className="mb-1.5 block text-sm font-medium text-ink">
              Subject <span className="text-muted">(optional)</span>
            </label>
            <input
              id="subject"
              name="subject"
              type="text"
              maxLength={200}
              value={values.subject}
              onChange={(event) => update('subject', event.target.value)}
              aria-invalid={Boolean(errors.subject)}
              aria-describedby={errors.subject ? 'subject-error' : undefined}
              className={fieldClass('subject')}
            />
            {errors.subject ? (
              <p id="subject-error" className="mt-1.5 text-xs text-red-600 dark:text-red-400">
                {errors.subject}
              </p>
            ) : null}
          </div>

          <div>
            <div className="mb-1.5 flex items-baseline justify-between gap-3">
              <label htmlFor="message" className="block text-sm font-medium text-ink">
                Message
              </label>
              <span className="font-mono text-[11px] text-muted">
                {values.message.length}/{MESSAGE_MAX}
              </span>
            </div>
            <textarea
              id="message"
              name="message"
              rows={6}
              maxLength={MESSAGE_MAX}
              required
              value={values.message}
              onChange={(event) => update('message', event.target.value)}
              aria-invalid={Boolean(errors.message)}
              aria-describedby={errors.message ? 'message-error' : undefined}
              className={`${fieldClass('message')} resize-y`}
            />
            {errors.message ? (
              <p id="message-error" className="mt-1.5 text-xs text-red-600 dark:text-red-400">
                {errors.message}
              </p>
            ) : null}
          </div>

          <div className="flex flex-wrap items-center gap-4">
            <button type="submit" className="btn-primary" disabled={status === 'sending'}>
              {status === 'sending' ? 'Sending…' : 'Send message'}
            </button>
            <p aria-live="polite" className="text-sm">
              {status === 'sent' ? (
                <span className="text-accent">
                  Thank you. Your message was sent.
                </span>
              ) : null}
            </p>
          </div>

          {formError ? (
            <p role="alert" className="rounded-lg border border-red-300 bg-red-50 px-4 py-3 text-sm text-red-700 dark:border-red-900 dark:bg-red-950/40 dark:text-red-300">
              {formError}
            </p>
          ) : null}
        </form>

        <aside className="space-y-6">
          <div className="card p-5">
            <p className="eyebrow">Direct</p>
            {socialLinks.length > 0 ? (
              <ul className="mt-3 space-y-2">
                {socialLinks.map((link) => (
                  <li key={link.label}>
                    <a
                      href={link.href}
                      target={link.href.startsWith('http') ? '_blank' : undefined}
                      rel={link.href.startsWith('http') ? 'noreferrer' : undefined}
                      className="text-sm text-ink underline decoration-line underline-offset-4 hover:decoration-accent"
                    >
                      {link.label}
                    </a>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="mt-3 text-sm text-muted">
                Use this form and I will reply by email.
              </p>
            )}
          </div>

          <div className="card p-5">
            <p className="eyebrow">Response time</p>
            <p className="mt-3 text-sm leading-relaxed text-muted">
              I read every message. Expect a reply within a few days.
            </p>
          </div>
        </aside>
      </div>
    </Section>
  )
}
