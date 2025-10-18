import { Routes, Route, Navigate } from 'react-router-dom'
import { MantineProvider, createTheme } from '@mantine/core'
import { Notifications } from '@mantine/notifications'
import { useAuthStore } from './lib/stores/auth'
import { Layout } from './components/Layout'
import { HomePage } from './pages/HomePage'
import { LoginPage } from './pages/LoginPage'
import { RegisterPage } from './pages/RegisterPage'
import { EmployerPage } from './pages/EmployerPage'
import { CandidatePage } from './pages/CandidatePage'
import { ChatPage } from './pages/ChatPage'
import { DialogPage } from './pages/DialogPage'

const theme = createTheme({
  primaryColor: 'blue',
  defaultRadius: 'md',
})

function App() {
  const { isAuthenticated, user } = useAuthStore()

  return (
    <MantineProvider theme={theme}>
      <Notifications />
      <Routes>
        {/* Public routes */}
        <Route path="/" element={<HomePage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        
        {/* Protected routes */}
        <Route path="/candidate" element={
          isAuthenticated ? <CandidatePage /> : <Navigate to="/login" />
        } />
        <Route path="/employer" element={
          isAuthenticated && user?.role === 'employer' ? <EmployerPage /> : <Navigate to="/login" />
        } />
        <Route path="/chat/:dialogId" element={
          isAuthenticated ? <ChatPage /> : <Navigate to="/login" />
        } />
        <Route path="/dialog/:dialogId" element={
          isAuthenticated ? <DialogPage /> : <Navigate to="/login" />
        } />
        
        {/* Catch all */}
        <Route path="*" element={<Navigate to="/" />} />
      </Routes>
    </MantineProvider>
  )
}

export default App
