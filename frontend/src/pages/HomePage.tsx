import { Container, Title, Text, Button, Group, Stack, Card, Grid } from '@mantine/core'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../lib/stores/auth'

export function HomePage() {
  const navigate = useNavigate()
  const { isAuthenticated, user } = useAuthStore()

  return (
    <Container size="lg" py="xl">
      <Stack align="center" spacing="xl">
        <Title order={1} size="h1" ta="center">
          SmartBot MVP
        </Title>
        <Text size="lg" ta="center" c="dimmed" maw={600}>
          AI-powered recruitment platform that matches candidates with job vacancies 
          through intelligent conversations.
        </Text>

        {!isAuthenticated ? (
          <Group>
            <Button size="lg" onClick={() => navigate('/login')}>
              Login
            </Button>
            <Button size="lg" variant="outline" onClick={() => navigate('/register')}>
              Register
            </Button>
          </Group>
        ) : (
          <Group>
            <Button size="lg" onClick={() => navigate('/candidate')}>
              Candidate Portal
            </Button>
            {user?.role === 'employer' && (
              <Button size="lg" variant="outline" onClick={() => navigate('/employer')}>
                Employer Portal
              </Button>
            )}
          </Group>
        )}

        <Grid mt="xl">
          <Grid.Col span={12} md={4}>
            <Card shadow="sm" padding="lg" radius="md" withBorder>
              <Title order={3} size="h3" mb="sm">
                For Candidates
              </Title>
              <Text size="sm" c="dimmed">
                Upload your resume and chat with our AI to clarify your skills and preferences. 
                Get matched with relevant job opportunities.
              </Text>
            </Card>
          </Grid.Col>
          
          <Grid.Col span={12} md={4}>
            <Card shadow="sm" padding="lg" radius="md" withBorder>
              <Title order={3} size="h3" mb="sm">
                For Employers
              </Title>
              <Text size="sm" c="dimmed">
                Post job vacancies and review AI-scored candidates. 
                See detailed match reasons and chat transcripts.
              </Text>
            </Card>
          </Grid.Col>
          
          <Grid.Col span={12} md={4}>
            <Card shadow="sm" padding="lg" radius="md" withBorder>
              <Title order={3} size="h3" mb="sm">
                Embeddable Widget
              </Title>
              <Text size="sm" c="dimmed">
                Easy integration with your existing website. 
                Add our chat widget to any page with a simple script tag.
              </Text>
            </Card>
          </Grid.Col>
        </Grid>
      </Stack>
    </Container>
  )
}
