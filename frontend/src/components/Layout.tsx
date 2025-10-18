import { AppShell, Header, Navbar, Text, Button, Group, Avatar } from '@mantine/core'
import { useAuthStore } from '../lib/stores/auth'
import { useNavigate } from 'react-router-dom'

interface LayoutProps {
  children: React.ReactNode
}

export function Layout({ children }: LayoutProps) {
  const { user, logout, isAuthenticated } = useAuthStore()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/')
  }

  return (
    <AppShell
      header={
        <Header height={60} p="md">
          <Group position="apart">
            <Text size="xl" weight={700}>
              SmartBot
            </Text>
            {isAuthenticated && (
              <Group>
                <Text size="sm">
                  {user?.email} ({user?.role})
                </Text>
                <Button variant="outline" size="sm" onClick={handleLogout}>
                  Logout
                </Button>
              </Group>
            )}
          </Group>
        </Header>
      }
    >
      {children}
    </AppShell>
  )
}
