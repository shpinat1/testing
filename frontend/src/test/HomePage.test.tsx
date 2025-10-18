import { render, screen } from '@testing-library/react'
import { BrowserRouter } from 'react-router-dom'
import { HomePage } from '../pages/HomePage'

const renderWithRouter = (component: React.ReactElement) => {
  return render(
    <BrowserRouter>
      {component}
    </BrowserRouter>
  )
}

describe('HomePage', () => {
  it('renders home page content', () => {
    renderWithRouter(<HomePage />)
    
    expect(screen.getByText('SmartBot MVP')).toBeInTheDocument()
    expect(screen.getByText(/AI-powered recruitment platform/)).toBeInTheDocument()
  })

  it('displays login and register buttons for unauthenticated users', () => {
    renderWithRouter(<HomePage />)
    
    expect(screen.getByText('Login')).toBeInTheDocument()
    expect(screen.getByText('Register')).toBeInTheDocument()
  })

  it('shows feature cards', () => {
    renderWithRouter(<HomePage />)
    
    expect(screen.getByText('For Candidates')).toBeInTheDocument()
    expect(screen.getByText('For Employers')).toBeInTheDocument()
    expect(screen.getByText('Embeddable Widget')).toBeInTheDocument()
  })
})
