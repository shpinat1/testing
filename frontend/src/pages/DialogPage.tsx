import { Container, Title, Text, Paper, Stack, Group, Badge, Divider } from '@mantine/core'
import { useParams } from 'react-router-dom'
import { useState, useEffect } from 'react'
import { api } from '@/lib/api'

interface Message {
  id: number
  sender: 'bot' | 'candidate'
  text: string
  language?: string
  created_at: string
}

interface Dialog {
  id: number
  candidate_id: number
  vacancy_id: number
  status: string
  created_at: string
}

export function DialogPage() {
  const { dialogId } = useParams<{ dialogId: string }>()
  const [messages, setMessages] = useState<Message[]>([])
  const [dialog, setDialog] = useState<Dialog | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const loadDialog = async () => {
      if (!dialogId) return
      
      try {
        const response = await api.get(`/chat/dialogs/${dialogId}/messages`)
        setDialog(response.data.dialog)
        setMessages(response.data.messages)
      } catch (error) {
        console.error('Failed to load dialog:', error)
      } finally {
        setLoading(false)
      }
    }

    loadDialog()
  }, [dialogId])

  if (loading) {
    return (
      <Container size="md" py="xl">
        <Paper withBorder shadow="sm" p="xl" radius="md">
          <Text>Loading...</Text>
        </Paper>
      </Container>
    )
  }

  if (!dialog) {
    return (
      <Container size="md" py="xl">
        <Paper withBorder shadow="sm" p="xl" radius="md">
          <Title order={2} mb="md">
            Dialog Not Found
          </Title>
          <Text c="dimmed">
            The requested dialog could not be found.
          </Text>
        </Paper>
      </Container>
    )
  }

  return (
    <Container size="md" py="xl">
      <Paper withBorder shadow="sm" p="xl" radius="md">
        <Stack spacing="md">
          <Group position="apart">
            <Title order={2}>
              Chat Transcript
            </Title>
            <Badge color={dialog.status === 'active' ? 'green' : 'gray'}>
              {dialog.status}
            </Badge>
          </Group>
          
          <Text c="dimmed">
            Dialog ID: {dialog.id} | Candidate: {dialog.candidate_id} | Vacancy: {dialog.vacancy_id}
          </Text>
          
          <Divider />
          
          <Stack spacing="md">
            {messages.map((message) => (
              <Paper
                key={message.id}
                p="md"
                style={{
                  backgroundColor: message.sender === 'candidate' ? '#e3f2fd' : '#f5f5f5',
                  borderLeft: `4px solid ${message.sender === 'candidate' ? '#2196f3' : '#757575'}`
                }}
              >
                <Group position="apart" mb="xs">
                  <Text weight={600} size="sm">
                    {message.sender === 'candidate' ? 'Candidate' : 'AI Bot'}
                  </Text>
                  <Text size="xs" c="dimmed">
                    {new Date(message.created_at).toLocaleString()}
                  </Text>
                </Group>
                <Text>{message.text}</Text>
                {message.language && (
                  <Text size="xs" c="dimmed" mt="xs">
                    Language: {message.language}
                  </Text>
                )}
              </Paper>
            ))}
          </Stack>
        </Stack>
      </Paper>
    </Container>
  )
}
