import React, { useRef, useEffect } from 'react'
import { ChatBubble } from './ChatBubble'
import { ChatInput } from './ChatInput'
import { ChatMessage } from '../../types/chat'
import {
  getLineDogPetName,
  lineDogAnimations,
} from '../desktop/lineDogAnimations'

interface ChatPanelProps {
  petId: string
  petName: string
  petNames: Record<string, string>
  messages: ChatMessage[]
  onSend: (text: string) => void
  onClose: () => void
}

export const ChatPanel: React.FC<ChatPanelProps> = ({
  petId,
  petName,
  petNames,
  messages,
  onSend,
  onClose,
}) => {
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const pet = getLineDogPetName(petId)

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
          <span className="chat-header-avatar">
            <img
              alt={petName}
              className="chat-header-avatar-image"
              src={lineDogAnimations[pet].idle}
            />
          </span>
          <div>
            <div className="chat-header-name">{petName}</div>
            <div className="chat-header-status">正在陪着你</div>
          </div>
        </div>
        <button className="chat-close-btn" onClick={onClose} title="关闭对话">
          ×
        </button>
      </div>

      {/* Messages */}
      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="chat-empty">
            <span className="chat-empty-emoji">🐾</span>
            <p>和 {petName} 打个招呼吧</p>
          </div>
        )}
        {messages.map((msg) => (
          <ChatBubble key={msg.id} message={msg} petNames={petNames} />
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
          width: 374px;
          height: min(590px, calc(100vh - 48px));
          background: #fffaf0;
          background: rgba(255, 250, 240, 0.96);
          backdrop-filter: blur(20px);
          border-radius: 24px;
          box-shadow: 0 18px 44px rgba(116, 81, 61, 0.18), 0 4px 12px rgba(244, 127, 120, 0.12);
          display: flex;
          flex-direction: column;
          overflow: hidden;
          pointer-events: auto;
          z-index: 50;
          animation: slideIn 0.3s ease;
          border: 1px solid rgba(244, 127, 120, 0.28);
        }

        .chat-panel::before {
          content: '';
          display: block;
          height: 3px;
          background: #f47f78;
          flex-shrink: 0;
        }

        @keyframes slideIn {
          from { opacity: 0; transform: translateY(-50%) translateX(20px); }
          to { opacity: 1; transform: translateY(-50%) translateX(0); }
        }

        .chat-header {
          display: flex;
          align-items: center;
          justify-content: space-between;
          padding: 14px 18px 12px;
          border-bottom: 1px solid rgba(244, 127, 120, 0.2);
          background: rgba(255, 247, 233, 0.9);
        }

        .chat-header-info {
          display: flex;
          align-items: center;
          gap: 10px;
        }

        .chat-header-avatar {
          display: flex;
          align-items: center;
          justify-content: center;
          width: 52px;
          height: 52px;
          overflow: hidden;
          border-radius: 18px;
          background: rgba(255, 255, 255, 0.72);
          border: 1px solid rgba(244, 127, 120, 0.2);
        }

        .chat-header-avatar-image {
          width: 62px;
          height: 62px;
          object-fit: contain;
        }

        .chat-header-name {
          font-size: 15px;
          font-weight: 600;
          color: #5f463b;
        }

        .chat-header-status {
          font-size: 11px;
          color: #d76864;
          font-weight: 500;
        }

        .chat-close-btn {
          background: none;
          border: none;
          font-size: 16px;
          color: #b67c73;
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
          background: rgba(244, 127, 120, 0.14);
          color: #8f514d;
        }

        .chat-messages {
          flex: 1;
          overflow-y: auto;
          padding: 18px 16px;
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
          color: #a5877b;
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
