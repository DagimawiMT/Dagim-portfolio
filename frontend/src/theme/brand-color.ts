/**
 * The primary brand color that the CMS controls.
 *
 * The color is applied as the ``--brand`` CSS custom property on <html>, so
 * every element that uses the accent color follows it. When the API cannot be
 * reached, the fallback color in index.css stays in place.
 */

/** Used until the CMS sends another color, and when the request fails. */
export const DEFAULT_BRAND_COLOR = '#2563eb'

const HEX_COLOR = /^#[0-9a-f]{6}$/i

/** A safe, lower-case #rrggbb color, or null when the value is not one. */
export function normalizeBrandColor(value: unknown): string | null {
  if (typeof value !== 'string') return null
  const color = value.trim()
  return HEX_COLOR.test(color) ? color.toLowerCase() : null
}

/** Readable text color for a button or link filled with this color. */
export function brandInk(color: string): string {
  const hex = color.replace('#', '')
  const channels = [0, 2, 4].map((start) => parseInt(hex.slice(start, start + 2), 16) / 255)
  const [red, green, blue] = channels.map((channel) =>
    channel <= 0.03928 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4,
  )
  const luminance = 0.2126 * red + 0.7152 * green + 0.0722 * blue
  return luminance > 0.45 ? '#0b0d0f' : '#ffffff'
}

/** Put the color on <html>, where index.css picks it up. */
export function applyBrandColor(color: string): void {
  const root = document.documentElement
  root.style.setProperty('--brand', color)
  root.style.setProperty('--brand-fg', brandInk(color))
}
