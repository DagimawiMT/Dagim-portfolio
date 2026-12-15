import { render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import type { ProjectSummary } from '../api/types'
import { ProjectsSection } from './ProjectsSection'

vi.mock('../api/portfolio', () => ({
  getProjects: vi.fn(),
  getFeaturedProjects: vi.fn(),
}))

import { getFeaturedProjects, getProjects } from '../api/portfolio'

function makeProject(overrides: Partial<ProjectSummary> = {}): ProjectSummary {
  return {
    title: 'Health Corner',
    slug: 'health-corner',
    short_description: 'A clinic booking app built with a team.',
    technologies: ['React', 'Django'],
    github_url: '',
    live_demo_url: '',
    image: null,
    is_featured: false,
    ...overrides,
  }
}

describe('ProjectsSection', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('shows an empty state when there are no projects', async () => {
    vi.mocked(getFeaturedProjects).mockResolvedValue([])
    vi.mocked(getProjects).mockResolvedValue([])

    render(<ProjectsSection />)

    expect(await screen.findByText('No projects are published yet.')).toBeInTheDocument()
  })

  it('shows featured and other projects without duplicates', async () => {
    vi.mocked(getFeaturedProjects).mockResolvedValue([
      makeProject({ is_featured: true }),
    ])
    vi.mocked(getProjects).mockResolvedValue([
      makeProject({ is_featured: true }),
      makeProject({ title: 'Maya Pictures', slug: 'maya-pictures' }),
    ])

    render(<ProjectsSection />)

    expect(await screen.findByText('Maya Pictures')).toBeInTheDocument()
    expect(screen.getAllByText('Health Corner')).toHaveLength(1)
    expect(screen.getByText('More work')).toBeInTheDocument()
    expect(screen.getAllByText('React').length).toBeGreaterThan(0)
  })

  it('shows a retry button when the API fails', async () => {
    vi.mocked(getFeaturedProjects).mockRejectedValue(new Error('boom'))
    vi.mocked(getProjects).mockResolvedValue([])

    render(<ProjectsSection />)

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'This part could not be loaded.',
    )
    expect(screen.getByRole('button', { name: /try again/i })).toBeInTheDocument()
  })
})
