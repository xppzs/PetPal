import React from 'react'
import { ChatMessage } from '../../types/chat'

interface ChatBubbleProps {
  message: ChatMessage
}

function formatTime(timestamp: number): string {
  const d = new Date(timestamp)
  return `${d.getHours().toString().padStart(2, '0')}:${d.getMinutes().toString().padStart(2, '0')}`
}

export const ChatBubble: React.FC<ChatBubbleProps> = ({ message }) => {
  const isUser = message.sender === 'user'

  return (
    <div className={`chat-bubble-row ${isUser ? 'user' : 'pet'}`}>
      {!isUser && (
        <span className="bubble-avatar">
          {message.targetPetId ? '🐾' : '🐾'}
        </span>
      )}
      <div className={`chat-bubble ${isUser ? 'bubble-user' : 'bubble-pet'}`}>
        <div className="bubble-text">{message.text}</div>
        {message.emotion && !isUser && (
          <span className="bubble-emotion">{message.emotion}</span>
        )}
        <div className="bubble-time">{formatTime(message.timestamp)}</div>
      </div>

      <style>{`
        .chat-bubble-row {
          display: flex;
          align-items: flex-end;
          gap: 8px;
          max-width: 85%;
        }

        .chat-bubble-row.user {
          align-self: flex-end;
          flex-direction: row-reverse;
        }

        .chat-bubble-row.pet {
          align-self: flex-start;
        }

        .bubble-avatar {
          font-size: 20px;
          flex-shrink: 0;
        }

        .chat-bubble {
          padding: 10px 14px;
          border-radius: 16px;
          font-size: 14px;
          line-height: 1.5;
          word-break: break-word;
          position: relative;
        }

        .bubble-user {
          background: #6366f1;
          color: white;
          border-bottom-right-radius: 4px;
        }

        .bubble-pet {
          background: #f3f4f6;
          color: #1f2937;
          border-bottom-left-radius: 4px;
        }

        .bubble-text {
          white-space: pre-wrap;
        }

        .bubble-emotion {
          font-size: 11px;
          color: #9ca3af;
          margin-left: 6px;
        }

        .bubble-time {
          font-size: 10px;
          margin-top: 4px;
          opacity: 0.6;
          text-align: ${isUser ? 'right' : 'left'};
        }
      `}</style>
    </div>
  )
}
