/** One function per API endpoint. Components never call Axios directly. */
import { api } from './client'
import type {
  Appearance,
  ContactMessageInput,
  Education,
  Experience,
  ProjectDetail,
  ProjectSummary,
  Skill,
  Technology,
} from './types'

export async function getSkills(): Promise<Skill[]> {
  const response = await api.get<Skill[]>('/skills/')
  return response.data
}

export async function getTechnologies(): Promise<Technology[]> {
  const response = await api.get<Technology[]>('/technologies/')
  return response.data
}

export async function getProjects(): Promise<ProjectSummary[]> {
  const response = await api.get<ProjectSummary[]>('/projects/')
  return response.data
}

export async function getFeaturedProjects(): Promise<ProjectSummary[]> {
  const response = await api.get<ProjectSummary[]>('/projects/featured/')
  return response.data
}

export async function getProject(slug: string): Promise<ProjectDetail> {
  const response = await api.get<ProjectDetail>(`/projects/${slug}/`)
  return response.data
}

export async function getExperience(): Promise<Experience[]> {
  const response = await api.get<Experience[]>('/experience/')
  return response.data
}

export async function getEducation(): Promise<Education[]> {
  const response = await api.get<Education[]>('/education/')
  return response.data
}

export async function getAppearance(): Promise<Appearance> {
  const response = await api.get<Appearance>('/appearance/')
  return response.data
}

export async function sendContactMessage(input: ContactMessageInput): Promise<void> {
  await api.post('/contact/', input)
}
