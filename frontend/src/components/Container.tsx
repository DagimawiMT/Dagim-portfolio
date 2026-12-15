import type { ReactNode } from 'react'

/** Keeps every section on the same width and side padding. */
export function Container({ children }: { children: ReactNode }) {
  return <div className="mx-auto w-full max-w-6xl px-5 sm:px-8">{children}</div>
}
