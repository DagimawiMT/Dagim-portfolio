/**
 * Shared Axios setup for the Django REST API.
 *
 * The base URL is one value: the API root, for example
 * http://127.0.0.1:8000/api. Change it with VITE_API_BASE_URL
 * (see frontend/.env.example). A trailing slash is removed, so a base URL
 * with or without one works.
 */
import axios from 'axios'

const fallbackBaseUrl = 'http://127.0.0.1:8000/api'

function resolveBaseUrl(): string {
  const configured = import.meta.env.VITE_API_BASE_URL?.trim()
  if (configured) return configured.replace(/\/+$/, '')
  if (import.meta.env.PROD) {
    // A production build must not silently call the local development server.
    throw new Error(
      'VITE_API_BASE_URL is missing. Set it to the production API root, for example https://your-service.onrender.com/api.',
    )
  }
  return fallbackBaseUrl
}

export const api = axios.create({
  baseURL: resolveBaseUrl(),
  headers: {
    'Content-Type': 'application/json',
  },
  // Render Free stops idle services. The first request can wait for a cold
  // start, which often takes more than 15 seconds, so allow 60 seconds.
  timeout: 60_000,
})

export interface HealthResponse {
  status: string
  service: string
  database: string
}

export async function getHealth(): Promise<HealthResponse> {
  const response = await api.get<HealthResponse>('/health/')
  return response.data
}

/** The HTTP status of a failed request, or 0 when no response arrived. */
export function getErrorStatus(error: unknown): number {
  if (axios.isAxiosError(error) && error.response) return error.response.status
  return 0
}

/** Read the ``detail`` text that Django REST Framework returns on errors. */
export function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const data = error.response?.data
    if (data && typeof data === 'object' && 'detail' in data) {
      const detail = (data as { detail?: unknown }).detail
      if (typeof detail === 'string') return detail
    }
    if (!error.response) return 'The server did not answer. Check that the API is running.'
    return `The request failed (status ${error.response.status}).`
  }
  return 'Something went wrong. Please try again.'
}

/**
 * Field errors from a 400 response, for example
 * ``{ "email": ["Enter a valid email address."] }`` becomes
 * ``{ email: "Enter a valid email address." }``.
 */
export function getFieldErrors(error: unknown): Record<string, string> {
  const result: Record<string, string> = {}
  if (!axios.isAxiosError(error) || !error.response) return result

  const data: unknown = error.response.data
  if (!data || typeof data !== 'object') return result

  for (const [field, value] of Object.entries(data as Record<string, unknown>)) {
    if (typeof value === 'string') result[field] = value
    else if (Array.isArray(value) && typeof value[0] === 'string') result[field] = value[0]
  }
  return result
}

/** Seconds the API asked us to wait, from the Retry-After header. */
export function getRetryAfterSeconds(error: unknown): number | null {
  if (!axios.isAxiosError(error) || !error.response) return null
  const raw = error.response.headers['retry-after']
  const seconds = Number(raw)
  return Number.isFinite(seconds) && seconds > 0 ? Math.ceil(seconds) : null
}
