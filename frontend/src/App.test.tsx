import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import App from './App'

// The page loads its content from the API. These tests only check the shell.
vi.mock('./api/portfolio', () => ({
  getAppearance: vi.fn(),
  getSkills: vi.fn(),
  getFeaturedProjects: vi.fn(),
  getProjects: vi.fn(),
  getExperience: vi.fn(),
  getEducation: vi.fn(),
  sendContactMessage: vi.fn(),
}))

import {
  getAppearance,
  getEducation,
  getExperience,
  getFeaturedProjects,
  getProjects,
  getSkills,
} from './api/portfolio'

describe('App', () => {
  beforeEach(() => {
    vi.mocked(getAppearance).mockResolvedValue({ primary_color: '#2563EB', updated_at: null })
    vi.mocked(getSkills).mockResolvedValue([])
    vi.mocked(getProjects).mockResolvedValue([])
    vi.mocked(getFeaturedProjects).mockResolvedValue([])
    vi.mocked(getExperience).mockResolvedValue([])
    vi.mocked(getEducation).mockResolvedValue([])
  })

  it('renders the hero with the profile name', async () => {
    render(
      <MemoryRouter>
        <App />
      </MemoryRouter>,
    )

    expect(screen.getByRole('heading', { level: 1, name: 'Dagim Mulat' })).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /view projects/i })).toHaveAttribute(
      'href',
      '#projects',
    )
  })

  it('shows every section heading in order', async () => {
    render(
      <MemoryRouter>
        <App />
      </MemoryRouter>,
    )

    const headings = screen.getAllByRole('heading', { level: 2 })
    expect(headings.map((heading) => heading.textContent)).toEqual([
      'About',
      'Skills',
      'Experience',
      'Projects',
      'Education',
      'Contact',
    ])
  })

  it('shows an empty state when the API returns no projects', async () => {
    render(
      <MemoryRouter>
        <App />
      </MemoryRouter>,
    )

    expect(await screen.findByText('No projects are published yet.')).toBeInTheDocument()
  })
})
