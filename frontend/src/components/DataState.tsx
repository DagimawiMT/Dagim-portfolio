import type { ReactNode } from 'react'

interface DataStateProps {
  loading: boolean
  error: string | null
  isEmpty: boolean
  emptyMessage: string
  onRetry?: () => void
  children: ReactNode
}

/**
 * Shows the right message for the four possible states of an API section:
 * loading, error, empty, or content.
 */
export function DataState({
  loading,
  error,
  isEmpty,
  emptyMessage,
  onRetry,
  children,
}: DataStateProps) {
  if (loading) {
    return (
      <div role="status" aria-live="polite" className="space-y-3">
        <span className="sr-only">Loading</span>
        <div className="h-16 animate-pulse rounded-xl border border-line bg-panel" />
        <div className="h-16 animate-pulse rounded-xl border border-line bg-panel" />
      </div>
    )
  }

  if (error) {
    return (
      <div role="alert" className="rounded-xl border border-line bg-panel p-5">
        <p className="text-sm text-ink">This part could not be loaded.</p>
        <p className="mt-1 text-sm text-muted">{error}</p>
        {onRetry ? (
          <button type="button" onClick={onRetry} className="btn-outline mt-4">
            Try again
          </button>
        ) : null}
      </div>
    )
  }

  if (isEmpty) {
    return (
      <p className="rounded-xl border border-dashed border-line bg-panel/60 p-5 text-sm text-muted">
        {emptyMessage}
      </p>
    )
  }

  return <>{children}</>
}
