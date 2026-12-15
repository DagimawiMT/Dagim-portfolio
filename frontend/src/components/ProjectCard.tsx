import type { ProjectSummary } from '../api/types'

/** One project card. The image and the links are optional on purpose. */
export function ProjectCard({
  project,
  featured = false,
}: {
  project: ProjectSummary
  featured?: boolean
}) {
  return (
    <article className="group flex h-full flex-col overflow-hidden rounded-xl border border-line bg-panel transition hover:border-accent/60">
      {project.image ? (
        <img
          src={project.image}
          alt={`Screenshot of ${project.title}`}
          loading="lazy"
          className="aspect-[16/9] w-full border-b border-line object-cover"
        />
      ) : null}

      <div className="flex flex-1 flex-col p-5">
        <div className="flex items-start justify-between gap-3">
          <h3
            className={`font-semibold tracking-tight text-ink ${featured ? 'text-lg' : 'text-base'}`}
          >
            {project.title}
          </h3>
          {project.is_featured ? (
            <span className="shrink-0 rounded-full border border-accent/40 px-2 py-0.5 font-mono text-[10px] uppercase tracking-wider text-accent">
              Featured
            </span>
          ) : null}
        </div>

        <p className="mt-2 text-sm leading-relaxed text-muted">{project.short_description}</p>

        {project.technologies.length > 0 ? (
          <ul className="mt-4 flex flex-wrap gap-1.5" aria-label="Technologies">
            {project.technologies.map((technology) => (
              <li
                key={technology}
                className="rounded-md border border-line bg-surface px-2 py-1 font-mono text-[11px] text-muted"
              >
                {technology}
              </li>
            ))}
          </ul>
        ) : null}

        {(project.github_url || project.live_demo_url) && (
          <div className="mt-5 flex flex-wrap gap-4 border-t border-line pt-4 text-sm">
            {project.live_demo_url ? (
              <a
                href={project.live_demo_url}
                target="_blank"
                rel="noreferrer"
                className="font-medium text-accent hover:underline"
              >
                Live demo
              </a>
            ) : null}
            {project.github_url ? (
              <a
                href={project.github_url}
                target="_blank"
                rel="noreferrer"
                className="font-medium text-accent hover:underline"
              >
                Source code
              </a>
            ) : null}
          </div>
        )}
      </div>
    </article>
  )
}
