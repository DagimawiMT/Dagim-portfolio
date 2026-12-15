import { useMemo } from 'react'
import { getSkills } from '../api/portfolio'
import type { Skill } from '../api/types'
import { DataState } from '../components/DataState'
import { Section } from '../components/Section'
import { useApiResource } from '../hooks/useApiResource'

/** The order I want the groups in, whatever order the API returns. */
const CATEGORY_ORDER = ['frontend', 'backend', 'database', 'mobile', 'tools', 'other']

interface SkillGroup {
  key: string
  label: string
  skills: Skill[]
}

function groupSkills(skills: Skill[]): SkillGroup[] {
  const groups = new Map<string, SkillGroup>()

  for (const skill of skills) {
    const group = groups.get(skill.category) ?? {
      key: skill.category,
      label: skill.category_label,
      skills: [],
    }
    group.skills.push(skill)
    groups.set(skill.category, group)
  }

  return [...groups.values()].sort((a, b) => {
    const indexA = CATEGORY_ORDER.indexOf(a.key)
    const indexB = CATEGORY_ORDER.indexOf(b.key)
    return (indexA === -1 ? 99 : indexA) - (indexB === -1 ? 99 : indexB)
  })
}

/** A small four-part level meter. The level is also written as text. */
function LevelMeter({ value }: { value: number }) {
  return (
    <span aria-hidden="true" className="inline-flex gap-0.5">
      {[1, 2, 3, 4].map((step) => (
        <span
          key={step}
          className={`h-1 w-3 rounded-full ${step <= value ? 'bg-accent' : 'bg-line'}`}
        />
      ))}
    </span>
  )
}

export function SkillsSection() {
  const skills = useApiResource(getSkills)
  const groups = useMemo(
    () => (skills.status === 'ready' ? groupSkills(skills.data) : []),
    [skills.status, skills.data],
  )

  return (
    <Section
      id="skills"
      index="02"
      title="Skills"
      description="Tools and languages I use, grouped by the part of the stack they belong to."
    >
      <DataState
        loading={skills.status === 'loading'}
        error={skills.status === 'error' ? skills.error : null}
        isEmpty={skills.status === 'ready' && skills.data.length === 0}
        emptyMessage="Skills are not published yet."
        onRetry={skills.reload}
      >
        <div className="grid gap-8 sm:grid-cols-2 lg:grid-cols-3">
          {groups.map((group) => (
            <div key={group.key}>
              <h3 className="font-mono text-xs uppercase tracking-wider text-muted">
                {group.label}
              </h3>
              <ul className="mt-3 space-y-2">
                {group.skills.map((skill) => (
                  <li
                    key={skill.id}
                    className="flex items-center justify-between gap-3 rounded-lg border border-line bg-panel px-3 py-2"
                  >
                    <span className="text-sm text-ink">{skill.name}</span>
                    {skill.proficiency ? (
                      <span className="flex items-center gap-2">
                        <span className="text-[11px] text-muted">{skill.proficiency_label}</span>
                        <LevelMeter value={skill.proficiency} />
                      </span>
                    ) : null}
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </DataState>
    </Section>
  )
}
