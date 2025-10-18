/**
 * SmartBot Embeddable Widget
 * Standalone web component for easy integration
 */

import React from 'react'
import ReactDOM from 'react-dom/client'
import { ChatWidget } from '../features/chat/ChatWidget'

interface SmartBotConfig {
  vacancyId?: string
  candidateId?: string
  locale?: string
  apiUrl?: string
}

class SmartBotWidget extends HTMLElement {
  private root: ReactDOM.Root | null = null
  private config: SmartBotConfig = {}

  constructor() {
    super()
    this.attachShadow({ mode: 'open' })
  }

  connectedCallback() {
    this.loadConfig()
    this.render()
    this.setupEventListeners()
  }

  disconnectedCallback() {
    if (this.root) {
      this.root.unmount()
    }
  }

  private loadConfig() {
    // Load config from data attributes
    this.config = {
      vacancyId: this.getAttribute('vacancy-id') || undefined,
      candidateId: this.getAttribute('candidate-id') || undefined,
      locale: this.getAttribute('data-locale') || 'en',
      apiUrl: this.getAttribute('data-api-url') || undefined
    }

    // Load config from window object
    if (window.SMARTBOT_CONFIG) {
      this.config = { ...this.config, ...window.SMARTBOT_CONFIG }
    }
  }

  private render() {
    if (!this.shadowRoot) return

    // Create container
    const container = document.createElement('div')
    container.style.cssText = `
      position: fixed;
      bottom: 20px;
      right: 20px;
      z-index: 1000;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    `

    this.shadowRoot.appendChild(container)

    // Render React component
    this.root = ReactDOM.createRoot(container)
    this.root.render(
      React.createElement(ChatWidget, {
        dialogId: parseInt(this.config.candidateId || '1'),
        onClose: () => this.close()
      })
    )
  }

  private setupEventListeners() {
    // Listen for postMessage events
    window.addEventListener('message', (event) => {
      if (event.data.type === 'smartbot') {
        this.handleMessage(event.data)
      }
    })
  }

  private handleMessage(data: any) {
    switch (data.action) {
      case 'open':
        this.show()
        break
      case 'close':
        this.close()
        break
      case 'setLocale':
        this.config.locale = data.locale
        this.render()
        break
    }
  }

  private show() {
    this.style.display = 'block'
  }

  private close() {
    this.style.display = 'none'
  }

  // Public API methods
  public open() {
    this.show()
  }

  public close() {
    this.close()
  }

  public setLocale(locale: string) {
    this.config.locale = locale
    this.render()
  }
}

// Register the custom element
if (!customElements.get('smartbot-widget')) {
  customElements.define('smartbot-widget', SmartBotWidget)
}

// Global API for programmatic control
declare global {
  interface Window {
    SMARTBOT_CONFIG?: SmartBotConfig
    SmartBot?: {
      open: () => void
      close: () => void
      setLocale: (locale: string) => void
    }
  }
}

// Initialize global API
window.SmartBot = {
  open: () => {
    const widget = document.querySelector('smartbot-widget') as SmartBotWidget
    widget?.open()
  },
  close: () => {
    const widget = document.querySelector('smartbot-widget') as SmartBotWidget
    widget?.close()
  },
  setLocale: (locale: string) => {
    const widget = document.querySelector('smartbot-widget') as SmartBotWidget
    widget?.setLocale(locale)
  }
}

export default SmartBotWidget
