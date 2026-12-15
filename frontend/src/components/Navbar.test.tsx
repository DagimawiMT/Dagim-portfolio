import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { ThemeProvider } from '../theme/ThemeProvider'
import { Navbar } from './Navbar'

describe('Navbar', () => {
  it('shows a link for every section', () => {
    render(
      <ThemeProvider>
        <Navbar />
      </ThemeProvider>,
    )

    for (const name of ['About', 'Skills', 'Experience', 'Projects', 'Education', 'Contact']) {
      expect(screen.getAllByRole('link', { name }).length).toBeGreaterThan(0)
    }
  })

  it('opens and closes the mobile menu', () => {
    render(
      <ThemeProvider>
        <Navbar />
      </ThemeProvider>,
    )

    const button = screen.getByRole('button', { name: /open menu/i })
    expect(button).toHaveAttribute('aria-expanded', 'false')

    fireEvent.click(button)

    expect(screen.getByRole('button', { name: /close menu/i })).toHaveAttribute(
      'aria-expanded',
      'true',
    )
    expect(document.getElementById('mobile-menu')).toBeInTheDocument()
  })
})
