import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { ChatWidget } from '../features/chat/ChatWidget'

// Mock WebSocket
const mockWebSocket = {
  send: jest.fn(),
  close: jest.fn(),
  readyState: 1, // OPEN
  onopen: null,
  onmessage: null,
  onclose: null,
  onerror: null
}

// Mock WebSocket constructor
global.WebSocket = jest.fn(() => mockWebSocket) as any

describe('ChatWidget', () => {
  beforeEach(() => {
    jest.clearAllMocks()
  })

  it('renders chat widget', () => {
    render(<ChatWidget dialogId={1} />)
    
    expect(screen.getByText('SmartBot Chat')).toBeInTheDocument()
    expect(screen.getByPlaceholderText('Type your message...')).toBeInTheDocument()
  })

  it('sends message when send button is clicked', async () => {
    render(<ChatWidget dialogId={1} />)
    
    const input = screen.getByPlaceholderText('Type your message...')
    const sendButton = screen.getByRole('button')
    
    fireEvent.change(input, { target: { value: 'Hello bot!' } })
    fireEvent.click(sendButton)
    
    await waitFor(() => {
      expect(mockWebSocket.send).toHaveBeenCalledWith(
        JSON.stringify({
          type: 'answer',
          text: 'Hello bot!',
          language: 'en'
        })
      )
    })
  })

  it('sends message when Enter key is pressed', async () => {
    render(<ChatWidget dialogId={1} />)
    
    const input = screen.getByPlaceholderText('Type your message...')
    
    fireEvent.change(input, { target: { value: 'Hello bot!' } })
    fireEvent.keyPress(input, { key: 'Enter', code: 'Enter' })
    
    await waitFor(() => {
      expect(mockWebSocket.send).toHaveBeenCalledWith(
        JSON.stringify({
          type: 'answer',
          text: 'Hello bot!',
          language: 'en'
        })
      )
    })
  })

  it('displays user messages', () => {
    render(<ChatWidget dialogId={1} />)
    
    // Simulate receiving a message
    const messageEvent = new MessageEvent('message', {
      data: JSON.stringify({
        type: 'question',
        message: 'Hello! How can I help you?',
        language: 'en'
      })
    })
    
    // Trigger the WebSocket message handler
    if (mockWebSocket.onmessage) {
      mockWebSocket.onmessage(messageEvent)
    }
    
    expect(screen.getByText('Hello! How can I help you?')).toBeInTheDocument()
  })

  it('handles WebSocket errors gracefully', () => {
    render(<ChatWidget dialogId={1} />)
    
    // Simulate WebSocket error
    const errorEvent = new ErrorEvent('error')
    if (mockWebSocket.onerror) {
      mockWebSocket.onerror(errorEvent)
    }
    
    // Widget should still be functional
    expect(screen.getByText('SmartBot Chat')).toBeInTheDocument()
  })
})
