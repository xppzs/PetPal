import React from 'react'
import { ChatMessage } from '../../types/chat'

interface ChatBubbleProps {
  message: ChatMessage
  petNames: Record<string, string>
}

function formatTime(timestamp: number): string {
  const d = new Date(timestamp)
  return `${d.getHours().toString().padStart(2, '0')}:${d.getMinutes().toString().padStart(2, '0')}`
}

export const ChatBubble: React.FC<ChatBubbleProps> = ({ message, petNames }) => {
  const isUser = message.sender === 'user'
  const speakerName = petNames[message.petId] ?? '小狗'
  const targetName = message.targetPetId
    ? petNames[message.targetPetId] ?? '伙伴'
    : null

  return (
    <div className={`chat-bubble-row ${isUser ? 'user' : 'pet'}`}>
      {!isUser && (
        <span className="bubble-avatar">🐾</span>
      )}
      <div className={`chat-bubble ${isUser ? 'bubble-user' : 'bubble-pet'}`}>
        {!isUser && (
          <div className="bubble-labels">
            <span className="bubble-speaker">{speakerName}</span>
            {targetName && <span className="bubble-target">对 {targetName} 说</span>}
          </div>
        )}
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
          background: #f47f78;
          color: white;
          border-bottom-right-radius: 4px;
        }

        .bubble-pet {
          background: rgba(255, 255, 255, 0.88);
          color: #5f463b;
          border-bottom-left-radius: 4px;
          border: 1px solid rgba(237, 196, 171, 0.68);
        }

        .bubble-labels {
          display: flex;
          align-items: baseline;
          gap: 6px;
          margin-bottom: 3px;
        }

        .bubble-speaker {
          color: #c75f5b;
          font-size: 11px;
          font-weight: 700;
        }

        .bubble-target {
          color: #a5877b;
          font-size: 10px;
        }

        .bubble-text {
          white-space: pre-wrap;
        }

        .bubble-emotion {
          font-size: 11px;
          color: #b67c73;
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
