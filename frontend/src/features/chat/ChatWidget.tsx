import { useState, useEffect, useRef } from 'react'
import { Container, Paper, TextInput, Button, Stack, Text, Group, ActionIcon } from '@mantine/core'
import { IconSend, IconMinus, IconX } from '@tabler/icons-react'
import { api } from '@/lib/api'

interface Message {
  id: number
  sender: 'bot' | 'candidate'
  text: string
  language?: string
  created_at: string
}

interface ChatWidgetProps {
  dialogId: number
  onClose?: () => void
}

export function ChatWidget({ dialogId, onClose }: ChatWidgetProps) {
  const [messages, setMessages] = useState<Message[]>([])
  const [inputText, setInputText] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [isMinimized, setIsMinimized] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const wsRef = useRef<WebSocket | null>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  useEffect(() => {
    // Load existing messages
    const loadMessages = async () => {
      try {
        const response = await api.get(`/chat/dialogs/${dialogId}/messages`)
        setMessages(response.data.messages)
      } catch (error) {
        console.error('Failed to load messages:', error)
      }
    }

    loadMessages()

    // Connect to WebSocket
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const wsUrl = `${protocol}//${window.location.host}/chat/${dialogId}`
    
    const ws = new WebSocket(wsUrl)
    wsRef.current = ws

    ws.onopen = () => {
      console.log('WebSocket connected')
    }

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data)
      
      if (data.type === 'question') {
        setMessages(prev => [...prev, {
          id: Date.now(),
          sender: 'bot',
          text: data.message,
          language: data.language,
          created_at: new Date().toISOString()
        }])
      } else if (data.type === 'wrapup') {
        setMessages(prev => [...prev, {
          id: Date.now(),
          sender: 'bot',
          text: data.message,
          language: data.language,
          created_at: new Date().toISOString()
        }])
      } else if (data.type === 'error') {
        console.error('Chat error:', data.message)
      }
    }

    ws.onclose = () => {
      console.log('WebSocket disconnected')
    }

    ws.onerror = (error) => {
      console.error('WebSocket error:', error)
    }

    return () => {
      ws.close()
    }
  }, [dialogId])

  const sendMessage = async () => {
    if (!inputText.trim() || isLoading) return

    const messageText = inputText.trim()
    setInputText('')
    setIsLoading(true)

    // Add user message to UI immediately
    const userMessage: Message = {
      id: Date.now(),
      sender: 'candidate',
      text: messageText,
      created_at: new Date().toISOString()
    }
    setMessages(prev => [...prev, userMessage])

    try {
      // Send message via WebSocket
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({
          type: 'answer',
          text: messageText,
          language: 'en'
        }))
      }
    } catch (error) {
      console.error('Failed to send message:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleKeyPress = (event: React.KeyboardEvent) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault()
      sendMessage()
    }
  }

  if (isMinimized) {
    return (
      <Paper
        style={{
          position: 'fixed',
          bottom: 20,
          right: 20,
          width: 60,
          height: 60,
          borderRadius: 30,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          cursor: 'pointer',
          zIndex: 1000
        }}
        shadow="lg"
        onClick={() => setIsMinimized(false)}
      >
        <Text size="sm">💬</Text>
      </Paper>
    )
  }

  return (
    <Paper
      style={{
        position: 'fixed',
        bottom: 20,
        right: 20,
        width: 400,
        height: 500,
        borderRadius: 12,
        zIndex: 1000,
        display: 'flex',
        flexDirection: 'column'
      }}
      shadow="lg"
    >
      {/* Header */}
      <Group position="apart" p="sm" style={{ borderBottom: '1px solid #e0e0e0' }}>
        <Text weight={600}>SmartBot Chat</Text>
        <Group spacing="xs">
          <ActionIcon
            size="sm"
            variant="subtle"
            onClick={() => setIsMinimized(true)}
          >
            <IconMinus size={16} />
          </ActionIcon>
          {onClose && (
            <ActionIcon
              size="sm"
              variant="subtle"
              onClick={onClose}
            >
              <IconX size={16} />
            </ActionIcon>
          )}
        </Group>
      </Group>

      {/* Messages */}
      <Stack
        spacing="sm"
        p="sm"
        style={{
          flex: 1,
          overflowY: 'auto',
          maxHeight: 350
        }}
      >
        {messages.map((message) => (
          <div
            key={message.id}
            style={{
              display: 'flex',
              justifyContent: message.sender === 'candidate' ? 'flex-end' : 'flex-start'
            }}
          >
            <Paper
              p="sm"
              style={{
                maxWidth: '80%',
                backgroundColor: message.sender === 'candidate' ? '#007bff' : '#f1f3f4',
                color: message.sender === 'candidate' ? 'white' : 'black',
                borderRadius: 18
              }}
            >
              <Text size="sm">{message.text}</Text>
            </Paper>
          </div>
        ))}
        
        {isLoading && (
          <div style={{ display: 'flex', justifyContent: 'flex-start' }}>
            <Paper p="sm" style={{ backgroundColor: '#f1f3f4', borderRadius: 18 }}>
              <Text size="sm" style={{ fontStyle: 'italic' }}>
                Bot is typing...
              </Text>
            </Paper>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </Stack>

      {/* Input */}
      <Group p="sm" style={{ borderTop: '1px solid #e0e0e0' }}>
        <TextInput
          placeholder="Type your message..."
          value={inputText}
          onChange={(event) => setInputText(event.currentTarget.value)}
          onKeyPress={handleKeyPress}
          style={{ flex: 1 }}
          disabled={isLoading}
        />
        <Button
          size="sm"
          onClick={sendMessage}
          disabled={!inputText.trim() || isLoading}
        >
          <IconSend size={16} />
        </Button>
      </Group>
    </Paper>
  )
}
