import type { ReactNode } from 'react'
import { formatMonthYear } from '../lib/format'

interface TimelineItemProps {
  start: string | null
  end: string | null
  title: string
  subtitle: string
  meta?: string
  description?: string
  children?: ReactNode
}

/** One dated entry in the experience or education list. */
export function TimelineItem({
  start,
  end,
  title,
  subtitle,
  meta,
  description,
  children,
}: TimelineItemProps) {
  const startLabel = formatMonthYear(start)
  const endLabel = end ? formatMonthYear(end) : null
  const dateRange = [startLabel, end ? (endLabel ?? 'Present') : null]
    .filter(Boolean)
    .join(' — ')

  return (
    <li className="relative border-l border-line pl-6 sm:pl-8">
      <span
        aria-hidden="true"
        className="absolute -left-[5px] top-2 size-2.5 rounded-full border-2 border-surface bg-accent"
      />
      {dateRange ? (
        <p className="font-mono text-xs uppercase tracking-wider text-muted">{dateRange}</p>
      ) : null}
      <h3 className="mt-2 text-base font-semibold text-ink">{title}</h3>
      <p className="text-sm text-muted">{subtitle}</p>
      {meta ? <p className="mt-1 text-xs text-muted">{meta}</p> : null}
      {description ? (
        <p className="mt-3 text-sm leading-relaxed text-muted">{description}</p>
      ) : null}
      {children}
    </li>
  )
}
