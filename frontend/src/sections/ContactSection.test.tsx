import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ContactSection } from './ContactSection'

// Only the request helpers are replaced. The form logic runs for real.
vi.mock('../api/portfolio', () => ({
  sendContactMessage: vi.fn(),
}))

vi.mock('../api/client', () => ({
  getErrorStatus: vi.fn(() => 0),
  getErrorMessage: vi.fn(() => 'The request failed (status 500).'),
  getFieldErrors: vi.fn(() => ({})),
  getRetryAfterSeconds: vi.fn(() => null),
}))

import { getErrorStatus, getErrorMessage, getFieldErrors, getRetryAfterSeconds } from '../api/client'
import { sendContactMessage } from '../api/portfolio'

function fillForm() {
  fireEvent.change(screen.getByLabelText(/^name$/i), { target: { value: 'Sara' } })
  fireEvent.change(screen.getByLabelText(/^email$/i), { target: { value: 'sara@example.com' } })
  fireEvent.change(screen.getByLabelText(/^message$/i), {
    target: { value: 'I would like to talk about a role.' },
  })
}

describe('ContactSection', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(getErrorStatus).mockReturnValue(0)
    vi.mocked(getErrorMessage).mockReturnValue('The request failed (status 500).')
    vi.mocked(getFieldErrors).mockReturnValue({})
    vi.mocked(getRetryAfterSeconds).mockReturnValue(null)
    vi.mocked(sendContactMessage).mockResolvedValue(undefined)
  })

  it('shows validation errors and sends nothing when the form is empty', async () => {
    render(<ContactSection />)

    fireEvent.click(screen.getByRole('button', { name: /send message/i }))

    expect(await screen.findByText('Please enter your name.')).toBeInTheDocument()
    expect(screen.getByText('Please enter your email address.')).toBeInTheDocument()
    expect(screen.getByText('Please write a message.')).toBeInTheDocument()
    expect(sendContactMessage).not.toHaveBeenCalled()
  })

  it('rejects an invalid email address before sending', async () => {
    render(<ContactSection />)

    fireEvent.change(screen.getByLabelText(/^name$/i), { target: { value: 'Sara' } })
    fireEvent.change(screen.getByLabelText(/^email$/i), { target: { value: 'sara@' } })
    fireEvent.change(screen.getByLabelText(/^message$/i), {
      target: { value: 'I would like to talk about a role.' },
    })
    fireEvent.click(screen.getByRole('button', { name: /send message/i }))

    expect(await screen.findByText('Enter a valid email address.')).toBeInTheDocument()
    expect(sendContactMessage).not.toHaveBeenCalled()
  })

  it('sends a valid message and shows a success note', async () => {
    render(<ContactSection />)

    fillForm()
    fireEvent.click(screen.getByRole('button', { name: /send message/i }))

    expect(await screen.findByText('Thank you. Your message was sent.')).toBeInTheDocument()
    expect(sendContactMessage).toHaveBeenCalledWith({
      name: 'Sara',
      email: 'sara@example.com',
      subject: '',
      message: 'I would like to talk about a role.',
    })
    expect(screen.getByLabelText(/^name$/i)).toHaveValue('')
  })

  it('explains the wait time when the API rate limit is reached', async () => {
    vi.mocked(getErrorStatus).mockReturnValue(429)
    vi.mocked(getRetryAfterSeconds).mockReturnValue(3600)
    vi.mocked(sendContactMessage).mockRejectedValue(new Error('429'))

    render(<ContactSection />)

    fillForm()
    fireEvent.click(screen.getByRole('button', { name: /send message/i }))

    const alert = await screen.findByRole('alert')
    expect(alert).toHaveTextContent('You have sent too many messages')
    expect(alert).toHaveTextContent('60 minutes')
  })

  it('shows the field errors the API returns', async () => {
    vi.mocked(getErrorStatus).mockReturnValue(400)
    vi.mocked(getFieldErrors).mockReturnValue({ email: 'Enter a valid email address.' })
    vi.mocked(sendContactMessage).mockRejectedValue(new Error('400'))

    render(<ContactSection />)

    fillForm()
    fireEvent.click(screen.getByRole('button', { name: /send message/i }))

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Please check the highlighted fields.',
    )
    expect(await screen.findByText('Enter a valid email address.')).toBeInTheDocument()
  })

  it('shows a general error when the server cannot be reached', async () => {
    vi.mocked(getErrorMessage).mockReturnValue('The server did not answer. Check that the API is running.')
    vi.mocked(sendContactMessage).mockRejectedValue(new Error('network'))

    render(<ContactSection />)

    fillForm()
    fireEvent.click(screen.getByRole('button', { name: /send message/i }))

    await waitFor(() =>
      expect(screen.getByRole('alert')).toHaveTextContent('The server did not answer.'),
    )
  })
})
