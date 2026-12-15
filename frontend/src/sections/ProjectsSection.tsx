import { getFeaturedProjects, getProjects } from '../api/portfolio'
import { DataState } from '../components/DataState'
import { ProjectCard } from '../components/ProjectCard'
import { Section } from '../components/Section'
import { useApiResource } from '../hooks/useApiResource'

/**
 * Projects come from two endpoints: the featured list and the full list.
 * The full list is shown after the featured cards, with no duplicates.
 */
export function ProjectsSection() {
  const featured = useApiResource(getFeaturedProjects)
  const all = useApiResource(getProjects)

  const loading = featured.status === 'loading' || all.status === 'loading'
  const error =
    featured.status === 'error'
      ? featured.error
      : all.status === 'error'
        ? all.error
        : null

  const featuredProjects = featured.status === 'ready' ? featured.data : []
  const featuredSlugs = new Set(featuredProjects.map((project) => project.slug))
  const otherProjects =
    all.status === 'ready' ? all.data.filter((project) => !featuredSlugs.has(project.slug)) : []

  const isEmpty =
    !loading && !error && featuredProjects.length === 0 && otherProjects.length === 0

  function retry() {
    featured.reload()
    all.reload()
  }

  return (
    <Section
      id="projects"
      index="04"
      title="Projects"
      description="Work I have built, alone or with a team. Details come straight from my project database."
    >
      <DataState
        loading={loading}
        error={error}
        isEmpty={isEmpty}
        emptyMessage="No projects are published yet."
        onRetry={retry}
      >
        <div className="space-y-10">
          {featuredProjects.length > 0 ? (
            <div className="grid gap-5 md:grid-cols-2">
              {featuredProjects.map((project) => (
                <ProjectCard key={project.slug} project={project} featured />
              ))}
            </div>
          ) : null}

          {otherProjects.length > 0 ? (
            <div>
              {featuredProjects.length > 0 ? (
                <h3 className="eyebrow mb-4">More work</h3>
              ) : null}
              <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
                {otherProjects.map((project) => (
                  <ProjectCard key={project.slug} project={project} />
                ))}
              </div>
            </div>
          ) : null}
        </div>
      </DataState>
    </Section>
  )
}
