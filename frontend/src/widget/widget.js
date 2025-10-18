/**
 * SmartBot Widget - Standalone JavaScript for embedding
 * This file can be included via script tag to embed the widget
 */

(function() {
  'use strict';

  // Configuration
  const config = {
    apiUrl: 'http://localhost:8000',
    widgetUrl: 'http://localhost:5173',
    ...window.SMARTBOT_CONFIG
  };

  // Widget HTML template
  const widgetHTML = `
    <div id="smartbot-widget" style="
      position: fixed;
      bottom: 20px;
      right: 20px;
      width: 400px;
      height: 500px;
      background: white;
      border-radius: 12px;
      box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
      border: 1px solid #e0e0e0;
      z-index: 1000;
      display: none;
      flex-direction: column;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    ">
      <div style="
        padding: 16px;
        border-bottom: 1px solid #e0e0e0;
        display: flex;
        justify-content: space-between;
        align-items: center;
        background: #f8f9fa;
        border-radius: 12px 12px 0 0;
      ">
        <div style="font-weight: 600; color: #333;">SmartBot Chat</div>
        <div style="display: flex; gap: 8px;">
          <button id="smartbot-minimize" style="
            background: none;
            border: none;
            cursor: pointer;
            padding: 4px;
            border-radius: 4px;
            color: #666;
          ">−</button>
          <button id="smartbot-close" style="
            background: none;
            border: none;
            cursor: pointer;
            padding: 4px;
            border-radius: 4px;
            color: #666;
          ">×</button>
        </div>
      </div>
      
      <div id="smartbot-messages" style="
        flex: 1;
        overflow-y: auto;
        padding: 16px;
        display: flex;
        flex-direction: column;
        gap: 12px;
      "></div>
      
      <div style="
        padding: 16px;
        border-top: 1px solid #e0e0e0;
        display: flex;
        gap: 8px;
      ">
        <input id="smartbot-input" type="text" placeholder="Type your message..." style="
          flex: 1;
          padding: 8px 12px;
          border: 1px solid #ddd;
          border-radius: 20px;
          outline: none;
          font-size: 14px;
        ">
        <button id="smartbot-send" style="
          padding: 8px 16px;
          background: #007bff;
          color: white;
          border: none;
          border-radius: 20px;
          cursor: pointer;
          font-size: 14px;
        ">Send</button>
      </div>
    </div>
    
    <div id="smartbot-toggle" style="
      position: fixed;
      bottom: 20px;
      right: 20px;
      width: 60px;
      height: 60px;
      background: #007bff;
      color: white;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      z-index: 1001;
      box-shadow: 0 4px 12px rgba(0, 123, 255, 0.3);
      font-size: 24px;
    ">💬</div>
  `;

  // Add widget to page
  document.body.insertAdjacentHTML('beforeend', widgetHTML);

  // Widget state
  let isOpen = false;
  let isMinimized = false;
  let messages = [];
  let ws = null;

  // DOM elements
  const widget = document.getElementById('smartbot-widget');
  const toggle = document.getElementById('smartbot-toggle');
  const messagesContainer = document.getElementById('smartbot-messages');
  const input = document.getElementById('smartbot-input');
  const sendButton = document.getElementById('smartbot-send');
  const minimizeButton = document.getElementById('smartbot-minimize');
  const closeButton = document.getElementById('smartbot-close');

  // Initialize widget
  function init() {
    // Event listeners
    toggle.addEventListener('click', toggleWidget);
    minimizeButton.addEventListener('click', minimizeWidget);
    closeButton.addEventListener('click', closeWidget);
    sendButton.addEventListener('click', sendMessage);
    input.addEventListener('keypress', function(e) {
      if (e.key === 'Enter') {
        sendMessage();
      }
    });

    // Connect to WebSocket
    connectWebSocket();
  }

  // Toggle widget visibility
  function toggleWidget() {
    if (isOpen) {
      closeWidget();
    } else {
      openWidget();
    }
  }

  // Open widget
  function openWidget() {
    isOpen = true;
    isMinimized = false;
    widget.style.display = 'flex';
    toggle.style.display = 'none';
    input.focus();
  }

  // Close widget
  function closeWidget() {
    isOpen = false;
    isMinimized = false;
    widget.style.display = 'none';
    toggle.style.display = 'flex';
  }

  // Minimize widget
  function minimizeWidget() {
    isMinimized = true;
    widget.style.width = '60px';
    widget.style.height = '60px';
    widget.style.borderRadius = '50%';
    widget.querySelector('#smartbot-messages').style.display = 'none';
    widget.querySelector('div:last-child').style.display = 'none';
  }

  // Connect to WebSocket
  function connectWebSocket() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/chat/1`; // Default dialog ID
    
    ws = new WebSocket(wsUrl);
    
    ws.onopen = function() {
      console.log('SmartBot WebSocket connected');
      addMessage('bot', 'Hello! I\'m here to help you with your job search. How can I assist you today?');
    };
    
    ws.onmessage = function(event) {
      const data = JSON.parse(event.data);
      
      if (data.type === 'question') {
        addMessage('bot', data.message);
      } else if (data.type === 'wrapup') {
        addMessage('bot', data.message);
      } else if (data.type === 'error') {
        addMessage('bot', 'Sorry, there was an error. Please try again.');
      }
    };
    
    ws.onclose = function() {
      console.log('SmartBot WebSocket disconnected');
    };
    
    ws.onerror = function(error) {
      console.error('SmartBot WebSocket error:', error);
    };
  }

  // Send message
  function sendMessage() {
    const text = input.value.trim();
    if (!text) return;
    
    addMessage('candidate', text);
    input.value = '';
    
    // Send via WebSocket
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify({
        type: 'answer',
        text: text,
        language: 'en'
      }));
    }
  }

  // Add message to chat
  function addMessage(sender, text) {
    const messageDiv = document.createElement('div');
    messageDiv.style.cssText = `
      display: flex;
      justify-content: ${sender === 'candidate' ? 'flex-end' : 'flex-start'};
      margin-bottom: 8px;
    `;
    
    const bubble = document.createElement('div');
    bubble.style.cssText = `
      max-width: 80%;
      padding: 12px 16px;
      border-radius: 18px;
      background: ${sender === 'candidate' ? '#007bff' : '#f1f3f4'};
      color: ${sender === 'candidate' ? 'white' : '#333'};
      word-wrap: break-word;
      font-size: 14px;
    `;
    bubble.textContent = text;
    
    messageDiv.appendChild(bubble);
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
  }

  // Public API
  window.SmartBot = {
    open: openWidget,
    close: closeWidget,
    setLocale: function(locale) {
      console.log('Setting locale to:', locale);
    }
  };

  // Initialize when DOM is ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

})();
