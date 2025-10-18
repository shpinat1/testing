import { Container, Title, Text, Paper, Stack } from '@mantine/core'
import { useParams } from 'react-router-dom'
import { ChatWidget } from '../features/chat/ChatWidget'

export function ChatPage() {
  const { dialogId } = useParams<{ dialogId: string }>()

  if (!dialogId) {
    return (
      <Container size="md" py="xl">
        <Paper withBorder shadow="sm" p="xl" radius="md">
          <Title order={2} mb="md">
            Chat Not Found
          </Title>
          <Text c="dimmed">
            The requested chat session could not be found.
          </Text>
        </Paper>
      </Container>
    )
  }

  return (
    <Container size="md" py="xl">
      <Paper withBorder shadow="sm" p="xl" radius="md">
        <Stack spacing="md">
          <Title order={2}>
            Chat Session
          </Title>
          <Text c="dimmed">
            Chat with our AI to clarify your profile and get matched with relevant opportunities.
          </Text>
          
          <ChatWidget dialogId={parseInt(dialogId)} />
        </Stack>
      </Paper>
    </Container>
  )
}
