/**
 * Fixed profile text and links.
 *
 * Only true information belongs here. Skills, projects, experience and
 * education come from the API, not from this file.
 *
 * Links are optional. Set VITE_GITHUB_URL, VITE_LINKEDIN_URL and
 * VITE_CONTACT_EMAIL in frontend/.env. A link with no value is not shown.
 */

const links = {
  github: import.meta.env.VITE_GITHUB_URL as string | undefined,
  linkedin: import.meta.env.VITE_LINKEDIN_URL as string | undefined,
  email: import.meta.env.VITE_CONTACT_EMAIL as string | undefined,
}

export const profile = {
  name: 'Dagim Mulat',
  role: 'Full-Stack Developer',
  headline: 'Computer Science graduate building for the web and mobile.',
  summary:
    'I finished a BSc in Computer Science at the University of Gondar and I am working towards full-stack development. I like building complete products: the screens people use, the API behind them, and the database that keeps the data.',
  about: [
    'I am a recent Computer Science graduate from the University of Gondar. My studies gave me a base in programming, data structures, databases and software design. I now spend most of my time turning that base into working applications.',
    'I am an aspiring full-stack developer. I work with JavaScript and React on the client, and with Node.js, Express.js and MongoDB on the server. I have also used React Native for mobile screens and REST APIs to connect the parts.',
    'My internship at CDHI put me close to real systems in health care: I helped customize and deploy the Bahmni EMR, supported pharmacy management work, and trained health facility staff. That work taught me that clear communication matters as much as clean code.',
  ],
  facts: [
    { label: 'Focus', value: 'Web and mobile application development' },
    {
      label: 'Comfortable with',
      value: 'JavaScript, React, React Native, Node.js, Express.js, MongoDB',
    },
    { label: 'Also using', value: 'REST APIs, Git' },
  ],
  links,
}

export interface ProfileLink {
  label: string
  href: string
}

/** Links that are configured, in display order. */
export const socialLinks: ProfileLink[] = [
  { label: 'GitHub', href: links.github ?? '' },
  { label: 'LinkedIn', href: links.linkedin ?? '' },
  { label: 'Email', href: links.email ? `mailto:${links.email}` : '' },
].filter((link) => link.href !== '')

/** Homepage sections, in page order. Used by the navbar and the footer. */
export const navigation = [
  { id: 'about', label: 'About' },
  { id: 'skills', label: 'Skills' },
  { id: 'experience', label: 'Experience' },
  { id: 'projects', label: 'Projects' },
  { id: 'education', label: 'Education' },
  { id: 'contact', label: 'Contact' },
]
