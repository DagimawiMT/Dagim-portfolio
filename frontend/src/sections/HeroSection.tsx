import { profile } from '../config/profile'
import { Container } from '../components/Container'
import { InteractiveName } from '../components/InteractiveName'

/** The first screen: who this is, what they do, and where to go next. */
export function HeroSection() {
  return (
    <section id="top" className="relative overflow-hidden">
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 -z-10 opacity-[0.35] [background-image:linear-gradient(to_right,var(--line)_1px,transparent_1px),linear-gradient(to_bottom,var(--line)_1px,transparent_1px)] [background-size:64px_64px] [mask-image:radial-gradient(ellipse_at_top,black,transparent_75%)]"
      />
      <Container>
        <div className="rise max-w-3xl py-20 sm:py-24 lg:py-28">
          <p className="eyebrow flex items-center gap-2">
            <span aria-hidden="true" className="size-1.5 rounded-full bg-accent" />
            {profile.role}
          </p>
          <InteractiveName
            text={profile.name}
            className="mt-5 text-4xl font-semibold leading-[1.05] tracking-tight text-ink sm:text-5xl lg:text-6xl"
          />
          <p className="mt-4 text-lg text-muted sm:text-xl">{profile.headline}</p>
          <p className="mt-6 max-w-xl text-base leading-relaxed text-muted">
            {profile.summary}
          </p>

          <div className="mt-9 flex flex-wrap gap-3">
            <a href="#projects" className="btn-primary">
              View projects
            </a>
            <a href="#contact" className="btn-outline">
              Contact me
            </a>
          </div>

          <p className="mt-10 border-t border-line pt-5 font-mono text-xs uppercase tracking-wider text-muted">
            BSc Computer Science <span aria-hidden="true">·</span> University of Gondar
          </p>
        </div>
      </Container>
    </section>
  )
}
