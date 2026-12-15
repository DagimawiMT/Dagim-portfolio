import { useEffect, useState } from 'react'
import { navigation, profile } from '../config/profile'
import { Container } from './Container'
import { ThemeToggle } from './ThemeToggle'

/**
 * Sticky top bar with the name, section links and the theme toggle.
 * On small screens the links move into a menu button.
 */
export function Navbar() {
  const [menuOpen, setMenuOpen] = useState(false)

  // Close the menu when the page becomes wide enough for the full bar.
  useEffect(() => {
    const query = window.matchMedia('(min-width: 768px)')
    function close() {
      if (query.matches) setMenuOpen(false)
    }
    query.addEventListener('change', close)
    return () => query.removeEventListener('change', close)
  }, [])

  const initials = profile.name
    .split(' ')
    .map((part) => part[0])
    .join('')

  return (
    <header className="sticky top-0 z-50 border-b border-line/80 bg-surface/85 backdrop-blur">
      <Container>
        <nav aria-label="Main" className="flex h-16 items-center justify-between gap-4">
          <a
            href="#top"
            aria-label={`${profile.name}, back to top`}
            className="flex items-center gap-2 text-sm font-semibold tracking-tight text-ink"
          >
            <span
              aria-hidden="true"
              className="grid size-8 place-items-center rounded-md border border-line bg-panel font-mono text-xs text-accent"
            >
              {initials}
            </span>
            <span className="hidden sm:inline">{profile.name}</span>
          </a>

          <ul className="hidden items-center gap-6 md:flex">
            {navigation.map((item) => (
              <li key={item.id}>
                <a
                  href={`#${item.id}`}
                  className="text-sm text-muted transition hover:text-ink"
                >
                  {item.label}
                </a>
              </li>
            ))}
          </ul>

          <div className="flex items-center gap-2">
            <ThemeToggle />
            <button
              type="button"
              className="inline-flex size-9 items-center justify-center rounded-full border border-line text-ink md:hidden"
              aria-expanded={menuOpen}
              aria-controls="mobile-menu"
              aria-label={menuOpen ? 'Close menu' : 'Open menu'}
              onClick={() => setMenuOpen((open) => !open)}
            >
              <span aria-hidden="true" className="space-y-1">
                <span className="block h-px w-4 bg-current" />
                <span className="block h-px w-4 bg-current" />
                <span className="block h-px w-4 bg-current" />
              </span>
            </button>
          </div>
        </nav>

        {menuOpen ? (
          <ul id="mobile-menu" className="flex flex-col gap-1 pb-4 md:hidden">
            {navigation.map((item) => (
              <li key={item.id}>
                <a
                  href={`#${item.id}`}
                  onClick={() => setMenuOpen(false)}
                  className="block rounded-md px-3 py-2 text-sm text-muted transition hover:bg-panel hover:text-ink"
                >
                  {item.label}
                </a>
              </li>
            ))}
          </ul>
        ) : null}
      </Container>
    </header>
  )
}
