import { getExperience } from '../api/portfolio'
import { DataState } from '../components/DataState'
import { Section } from '../components/Section'
import { TimelineItem } from '../components/TimelineItem'
import { useApiResource } from '../hooks/useApiResource'

export function ExperienceSection() {
  const experience = useApiResource(getExperience)

  return (
    <Section
      id="experience"
      index="03"
      title="Experience"
      description="Work where I have shipped, supported and learned from real systems."
    >
      <DataState
        loading={experience.status === 'loading'}
        error={experience.status === 'error' ? experience.error : null}
        isEmpty={experience.status === 'ready' && experience.data.length === 0}
        emptyMessage="No work experience is published yet."
        onRetry={experience.reload}
      >
        <ul className="space-y-8">
          {experience.status === 'ready'
            ? experience.data.map((item) => (
                <TimelineItem
                  key={item.id}
                  start={item.start_date}
                  end={item.end_date}
                  title={item.position}
                  subtitle={item.organization}
                  meta={[item.employment_type_label, item.location]
                    .filter(Boolean)
                    .join(' · ')}
                  description={item.description}
                />
              ))
            : null}
        </ul>
      </DataState>
    </Section>
  )
}
