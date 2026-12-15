import { render, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { BrandColor } from './BrandColor'
import { applyBrandColor, brandInk, normalizeBrandColor } from './brand-color'

vi.mock('../api/portfolio', () => ({ getAppearance: vi.fn() }))

import { getAppearance } from '../api/portfolio'

function brandVariable(): string {
  return document.documentElement.style.getPropertyValue('--brand')
}

describe('brand color helpers', () => {
  it('accepts a six-digit hex color and ignores the case', () => {
    expect(normalizeBrandColor('#2563EB')).toBe('#2563eb')
    expect(normalizeBrandColor('  #0f766e ')).toBe('#0f766e')
  })

  it('rejects values that are not a six-digit hex color', () => {
    expect(normalizeBrandColor('blue')).toBeNull()
    expect(normalizeBrandColor('#2563E')).toBeNull()
    expect(normalizeBrandColor('#2563EB0')).toBeNull()
    expect(normalizeBrandColor('')).toBeNull()
    expect(normalizeBrandColor(null)).toBeNull()
    expect(normalizeBrandColor(undefined)).toBeNull()
  })

  it('picks a readable text color for the button fill', () => {
    expect(brandInk('#2563eb')).toBe('#ffffff')
    expect(brandInk('#ffffff')).toBe('#0b0d0f')
    expect(brandInk('#fde68a')).toBe('#0b0d0f')
  })
})

describe('BrandColor', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    document.documentElement.style.removeProperty('--brand')
    document.documentElement.style.removeProperty('--brand-fg')
  })

  afterEach(() => {
    document.documentElement.style.removeProperty('--brand')
    document.documentElement.style.removeProperty('--brand-fg')
  })

  it('applies the color saved in the CMS', async () => {
    vi.mocked(getAppearance).mockResolvedValue({ primary_color: '#0F766E', updated_at: null })

    render(<BrandColor />)

    await waitFor(() => expect(brandVariable()).toBe('#0f766e'))
    expect(document.documentElement.style.getPropertyValue('--brand-fg')).toBe('#ffffff')
  })

  it('keeps the fallback color when the API fails', async () => {
    vi.mocked(getAppearance).mockRejectedValue(new Error('offline'))

    render(<BrandColor />)

    await waitFor(() => expect(getAppearance).toHaveBeenCalled())
    expect(brandVariable()).toBe('')
  })

  it('ignores a color the server sends that is not valid', async () => {
    vi.mocked(getAppearance).mockResolvedValue({ primary_color: 'blue', updated_at: null })

    render(<BrandColor />)

    await waitFor(() => expect(getAppearance).toHaveBeenCalled())
    expect(brandVariable()).toBe('')
  })

  it('sets both custom properties in one call', () => {
    applyBrandColor('#ffffff')

    expect(brandVariable()).toBe('#ffffff')
    expect(document.documentElement.style.getPropertyValue('--brand-fg')).toBe('#0b0d0f')
  })
})
