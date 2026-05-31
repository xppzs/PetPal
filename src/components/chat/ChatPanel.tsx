import React, { useRef, useEffect } from 'react'
import { ChatBubble } from './ChatBubble'
import { ChatInput } from './ChatInput'
import { ChatMessage } from '../../types/chat'

interface ChatPanelProps {
  petId: string
  petName: string
  messages: ChatMessage[]
  onSend: (text: string) => void
  onClose: () => void
}

export const ChatPanel: React.FC<ChatPanelProps> = ({
  petId,
  petName,
  messages,
  onSend,
  onClose,
}) => {
  const messagesEndRef = useRef<HTMLDivElement>(null)

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  return (
    <div
      className="chat-panel"
      onMouseEnter={() => window.electronAPI?.setIgnoreMouseEvents(false)}
      onMouseLeave={() => window.electronAPI?.setIgnoreMouseEvents(true)}
    >
      {/* Header */}
      <div className="chat-header">
        <div className="chat-header-info">
          <span className="chat-header-avatar">🐾</span>
          <div>
            <div className="chat-header-name">{petName}</div>
            <div className="chat-header-status">Online</div>
          </div>
        </div>
        <button className="chat-close-btn" onClick={onClose} title="Close">
          ✕
        </button>
      </div>

      {/* Messages */}
      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="chat-empty">
            <span className="chat-empty-emoji">👋</span>
            <p>和 {petName} 打个招呼吧！</p>
          </div>
        )}
        {messages.map((msg) => (
          <ChatBubble key={msg.id} message={msg} />
        ))}
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <ChatInput onSend={onSend} placeholder={`和 ${petName} 说点什么...`} />

      <style>{`
        .chat-panel {
          position: fixed;
          right: 20px;
          top: 50%;
          transform: translateY(-50%);
          width: 360px;
          height: 560px;
          background: rgba(255, 255, 255, 0.95);
          backdrop-filter: blur(20px);
          border-radius: 16px;
          box-shadow: 0 8px 40px rgba(0, 0, 0, 0.15);
          display: flex;
          flex-direction: column;
          overflow: hidden;
          pointer-events: auto;
          z-index: 50;
          animation: slideIn 0.3s ease;
          border: 1px solid rgba(255, 255, 255, 0.6);
        }

        @keyframes slideIn {
          from { opacity: 0; transform: translateY(-50%) translateX(20px); }
          to { opacity: 1; transform: translateY(-50%) translateX(0); }
        }

        .chat-header {
          display: flex;
          align-items: center;
          justify-content: space-between;
          padding: 14px 16px;
          border-bottom: 1px solid rgba(0, 0, 0, 0.06);
          background: rgba(255, 255, 255, 0.8);
        }

        .chat-header-info {
          display: flex;
          align-items: center;
          gap: 10px;
        }

        .chat-header-avatar {
          font-size: 28px;
        }

        .chat-header-name {
          font-size: 15px;
          font-weight: 600;
          color: #1f2937;
        }

        .chat-header-status {
          font-size: 11px;
          color: #22c55e;
          font-weight: 500;
        }

        .chat-close-btn {
          background: none;
          border: none;
          font-size: 16px;
          color: #9ca3af;
          cursor: pointer;
          width: 28px;
          height: 28px;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: all 0.2s;
        }

        .chat-close-btn:hover {
          background: rgba(0, 0, 0, 0.06);
          color: #4b5563;
        }

        .chat-messages {
          flex: 1;
          overflow-y: auto;
          padding: 16px;
          display: flex;
          flex-direction: column;
          gap: 8px;
        }

        .chat-empty {
          flex: 1;
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          color: #9ca3af;
          gap: 8px;
        }

        .chat-empty-emoji {
          font-size: 36px;
        }

        .chat-empty p {
          font-size: 14px;
        }
      `}</style>
    </div>
  )
}
