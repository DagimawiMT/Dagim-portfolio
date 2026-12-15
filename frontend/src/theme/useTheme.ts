import { useContext } from 'react'
import { ThemeContext } from './theme-context'

/** Read the current theme and the toggle function. */
export function useTheme() {
  const value = useContext(ThemeContext)
  if (!value) throw new Error('useTheme must be used inside ThemeProvider')
  return value
}
