import { Footer } from '../components/Footer'
import { Navbar } from '../components/Navbar'
import { AboutSection } from '../sections/AboutSection'
import { ContactSection } from '../sections/ContactSection'
import { EducationSection } from '../sections/EducationSection'
import { ExperienceSection } from '../sections/ExperienceSection'
import { HeroSection } from '../sections/HeroSection'
import { ProjectsSection } from '../sections/ProjectsSection'
import { SkillsSection } from '../sections/SkillsSection'

/** The portfolio homepage: every section in reading order. */
export default function HomePage() {
  return (
    <div className="min-h-dvh bg-surface">
      <a
        href="#main"
        className="absolute left-4 top-3 z-[60] -translate-y-16 rounded-md bg-accent px-3 py-2 text-sm text-accent-fg transition focus:translate-y-0"
      >
        Skip to content
      </a>
      <Navbar />
      <main id="main">
        <HeroSection />
        <AboutSection />
        <SkillsSection />
        <ExperienceSection />
        <ProjectsSection />
        <EducationSection />
        <ContactSection />
      </main>
      <Footer />
    </div>
  )
}
