import { navigation, profile, socialLinks } from '../config/profile'
import { Container } from './Container'

export function Footer() {
  const year = new Date().getFullYear()

  return (
    <footer className="border-t border-line py-10">
      <Container>
        <div className="flex flex-col gap-8 sm:flex-row sm:justify-between">
          <div className="max-w-sm">
            <p className="text-sm font-semibold text-ink">{profile.name}</p>
            <p className="mt-2 text-sm leading-relaxed text-muted">
              Full-stack developer working with React, Node.js and REST APIs.
            </p>
          </div>

          <div className="flex flex-col gap-6 sm:flex-row sm:gap-12">
            <div>
              <p className="eyebrow">Sections</p>
              <ul className="mt-3 space-y-2">
                {navigation.map((item) => (
                  <li key={item.id}>
                    <a href={`#${item.id}`} className="text-sm text-muted hover:text-ink">
                      {item.label}
                    </a>
                  </li>
                ))}
              </ul>
            </div>

            <div>
              <p className="eyebrow">Elsewhere</p>
              <ul className="mt-3 space-y-2">
                {socialLinks.length > 0 ? (
                  socialLinks.map((link) => (
                    <li key={link.label}>
                      <a
                        href={link.href}
                        target={link.href.startsWith('http') ? '_blank' : undefined}
                        rel={link.href.startsWith('http') ? 'noreferrer' : undefined}
                        className="text-sm text-muted hover:text-ink"
                      >
                        {link.label}
                      </a>
                    </li>
                  ))
                ) : (
                  <li className="text-sm text-muted">Links coming soon.</li>
                )}
                <li>
                  <a href="#top" className="text-sm text-muted hover:text-ink">
                    Back to top
                  </a>
                </li>
              </ul>
            </div>
          </div>
        </div>

        <p className="mt-10 border-t border-line pt-6 text-xs text-muted">
          © {year} {profile.name}. Built with React, Django REST Framework and PostgreSQL.
        </p>
      </Container>
    </footer>
  )
}
