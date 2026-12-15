import type { ReactNode } from 'react'
import { Container } from './Container'

interface SectionProps {
  id: string
  index: string
  title: string
  description?: string
  children: ReactNode
}

/**
 * One page section: a number and a title above the content.
 * The number makes the page read like an ordered document, not a set of cards.
 */
export function Section({ id, index, title, description, children }: SectionProps) {
  return (
    <section id={id} aria-labelledby={`${id}-title`} className="scroll-mt-24 py-16 sm:py-20">
      <Container>
        <div className="flex flex-col gap-3 border-t border-line pt-8">
          <p className="eyebrow">
            {index} <span aria-hidden="true">/</span> {title}
          </p>
          <h2
            id={`${id}-title`}
            className="max-w-2xl text-2xl font-semibold tracking-tight text-ink sm:text-3xl"
          >
            {title}
          </h2>
          {description ? (
            <p className="max-w-2xl text-base leading-relaxed text-muted">{description}</p>
          ) : null}
        </div>
        <div className="mt-8">{children}</div>
      </Container>
    </section>
  )
}
