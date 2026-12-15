/** Shapes returned by the Django REST API. Keep them in one place. */

export interface Skill {
  id: number
  name: string
  category: string
  category_label: string
  proficiency: number | null
  proficiency_label: string
  display_order: number
}

export interface Technology {
  id: number
  name: string
}

export interface ProjectSummary {
  title: string
  slug: string
  short_description: string
  technologies: string[]
  github_url: string
  live_demo_url: string
  image: string | null
  is_featured: boolean
}

export interface ProjectDetail extends ProjectSummary {
  full_description: string
  created_at: string
  updated_at: string
}

export interface Experience {
  id: number
  organization: string
  position: string
  employment_type: string
  employment_type_label: string
  location: string
  start_date: string
  end_date: string | null
  is_current: boolean
  description: string
  display_order: number
}

export interface Education {
  id: number
  institution: string
  qualification: string
  field_of_study: string
  start_date: string | null
  end_date: string | null
  description: string
  display_order: number
}

/** Appearance settings saved in the CMS. The site reads these, never writes them. */
export interface Appearance {
  primary_color: string
  updated_at: string | null
}

/** What the contact form sends. The server adds the dates and read flag. */
export interface ContactMessageInput {
  name: string
  email: string
  subject?: string
  message: string
}
