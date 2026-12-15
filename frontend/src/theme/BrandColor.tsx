import { useEffect } from 'react'
import { getAppearance } from '../api/portfolio'
import { applyBrandColor, normalizeBrandColor } from './brand-color'

/**
 * Reads the saved brand color once and applies it to the page.
 *
 * Nothing is rendered. A failed request is ignored, so the fallback color in
 * index.css keeps the site looking right while the API is unavailable.
 */
export function BrandColor() {
  useEffect(() => {
    let active = true

    getAppearance()
      .then((appearance) => {
        if (!active) return
        const color = normalizeBrandColor(appearance?.primary_color)
        if (color) applyBrandColor(color)
      })
      .catch(() => {
        // Keep the CSS fallback color.
      })

    return () => {
      active = false
    }
  }, [])

  return null
}
