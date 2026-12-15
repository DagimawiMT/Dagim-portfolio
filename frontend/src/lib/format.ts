/** Small formatting helpers for dates and text. */

const monthYear = new Intl.DateTimeFormat('en', { month: 'short', year: 'numeric' })

/** "2026-01-15" -> "Jan 2026". Returns null when the date is missing. */
export function formatMonthYear(value: string | null | undefined): string | null {
  if (!value) return null
  const date = new Date(`${value.slice(0, 10)}T00:00:00Z`)
  if (Number.isNaN(date.getTime())) return null
  return monthYear.format(date)
}

/** Split a plain-text description into paragraphs on blank lines. */
export function toParagraphs(text: string): string[] {
  return text
    .split(/\n{2,}/)
    .map((part) => part.trim())
    .filter(Boolean)
}
