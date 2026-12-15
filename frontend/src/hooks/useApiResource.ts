import { useCallback, useEffect, useState } from 'react'
import { getErrorMessage } from '../api/client'

/** Loading state for one API call: it is loading, ready, or failed. */
export type ResourceState<T> =
  | { status: 'loading'; data: null; error: null }
  | { status: 'ready'; data: T; error: null }
  | { status: 'error'; data: null; error: string }

/**
 * Load data from the API once, with a way to try again.
 *
 * Pass a function that is defined outside the component (for example
 * ``getSkills`` from ``api/portfolio``), so the effect does not run on every
 * render.
 */
export function useApiResource<T>(loader: () => Promise<T>) {
  const [state, setState] = useState<ResourceState<T>>({
    status: 'loading',
    data: null,
    error: null,
  })
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    let active = true

    loader()
      .then((data) => {
        if (active) setState({ status: 'ready', data, error: null })
      })
      .catch((error: unknown) => {
        if (active) setState({ status: 'error', data: null, error: getErrorMessage(error) })
      })

    return () => {
      active = false
    }
  }, [loader, attempt])

  const reload = useCallback(() => {
    setState({ status: 'loading', data: null, error: null })
    setAttempt((count) => count + 1)
  }, [])

  return { ...state, reload }
}
