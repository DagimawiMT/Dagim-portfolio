import { Section } from '../components/Section'
import { profile } from '../config/profile'

/** Education and background in my own words. The dates live in the API data. */
export function AboutSection() {
  return (
    <Section
      id="about"
      index="01"
      title="About"
      description="A short background: where I started, what I work with, and how I like to work."
    >
      <div className="grid gap-10 lg:grid-cols-[1.4fr_1fr]">
        <div className="space-y-4">
          {profile.about.map((paragraph) => (
            <p key={paragraph} className="max-w-2xl text-base leading-relaxed text-muted">
              {paragraph}
            </p>
          ))}
        </div>

        <dl className="divide-y divide-line border-y border-line">
          {profile.facts.map((fact) => (
            <div key={fact.label} className="grid gap-1 py-4 sm:grid-cols-[7rem_1fr] sm:gap-4">
              <dt className="font-mono text-[11px] uppercase tracking-wider text-muted">
                {fact.label}
              </dt>
              <dd className="text-sm leading-relaxed text-ink">{fact.value}</dd>
            </div>
          ))}
        </dl>
      </div>
    </Section>
  )
}
