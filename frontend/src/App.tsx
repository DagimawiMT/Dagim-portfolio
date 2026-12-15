import { Route, Routes } from 'react-router-dom'
import HomePage from './pages/HomePage'
import { BrandColor } from './theme/BrandColor'
import { ThemeProvider } from './theme/ThemeProvider'

/** Route table. The portfolio is one page with anchored sections. */
function App() {
  return (
    <ThemeProvider>
      <BrandColor />
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="*" element={<HomePage />} />
      </Routes>
    </ThemeProvider>
  )
}

export default App
