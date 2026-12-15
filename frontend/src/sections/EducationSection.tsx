import { getEducation } from '../api/portfolio'
import { DataState } from '../components/DataState'
import { Section } from '../components/Section'
import { TimelineItem } from '../components/TimelineItem'
import { useApiResource } from '../hooks/useApiResource'

export function EducationSection() {
  const education = useApiResource(getEducation)

  return (
    <Section
      id="education"
      index="05"
      title="Education"
      description="The studies behind the work."
    >
      <DataState
        loading={education.status === 'loading'}
        error={education.status === 'error' ? education.error : null}
        isEmpty={education.status === 'ready' && education.data.length === 0}
        emptyMessage="No education entries are published yet."
        onRetry={education.reload}
      >
        <ul className="space-y-8">
          {education.status === 'ready'
            ? education.data.map((item) => (
                <TimelineItem
                  key={item.id}
                  start={item.start_date}
                  end={item.end_date}
                  title={item.qualification}
                  subtitle={item.institution}
                  meta={item.field_of_study}
                  description={item.description}
                />
              ))
            : null}
        </ul>
      </DataState>
    </Section>
  )
}
