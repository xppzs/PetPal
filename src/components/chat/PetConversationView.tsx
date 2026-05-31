import React, { useRef, useEffect } from 'react'
import { PetConversation } from '../../stores/chatStore'
import { ChatMessage } from '../../types/chat'

interface PetInfo {
  name: string
  emoji: string
  color: string
}

interface PetConversationViewProps {
  conversation: PetConversation
  petInfoMap: Record<string, PetInfo>
  onClose: () => void
}

function formatTime(timestamp: number): string {
  const d = new Date(timestamp)
  return `${d.getHours().toString().padStart(2, '0')}:${d.getMinutes().toString().padStart(2, '0')}`
}

const PetBubble: React.FC<{ message: ChatMessage; petInfo: PetInfo; isLeft: boolean }> = ({
  message,
  petInfo,
  isLeft,
}) => (
  <div className={`pet-convo-message ${isLeft ? 'left' : 'right'}`}>
    {isLeft && (
      <div className="pet-convo-message-avatar">
        <span className="pet-convo-emoji">{petInfo.emoji}</span>
      </div>
    )}
    <div className={`pet-convo-bubble ${isLeft ? 'bubble-left' : 'bubble-right'}`}>
      <div className="pet-convo-bubble-name" style={{ color: petInfo.color }}>
        {petInfo.name}
      </div>
      <div className="pet-convo-bubble-text">{message.text}</div>
      {message.emotion && (
        <span className="pet-convo-bubble-emotion">{message.emotion}</span>
      )}
      <div className="pet-convo-bubble-time">{formatTime(message.timestamp)}</div>
    </div>
    {!isLeft && (
      <div className="pet-convo-message-avatar">
        <span className="pet-convo-emoji">{petInfo.emoji}</span>
      </div>
    )}
  </div>
)

export const PetConversationView: React.FC<PetConversationViewProps> = ({
  conversation,
  petInfoMap,
  onClose,
}) => {
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const { participants, topic, messages, active } = conversation

  const petA = participants[0]
  const petB = participants[1]
  const infoA = petInfoMap[petA]
  const infoB = petInfoMap[petB]

  // Auto-scroll to latest message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const getPetInfo = (petId: string): PetInfo => {
    return petInfoMap[petId] || { name: petId, emoji: '🐾', color: '#6366f1' }
  }

  return (
    <div className="pet-convo-panel">
      {/* Header */}
      <div className="pet-convo-header">
        <div className="pet-convo-header-top">
          <div className="pet-convo-title">
            <span>💬</span>
            <span className="pet-convo-topic">{topic || '宠物对话'}</span>
          </div>
          {!active && (
            <button className="pet-convo-close-btn" onClick={onClose} title="关闭">
              ✕
            </button>
          )}
        </div>
        <div className="pet-convo-participants">
          <span className="pet-convo-participant">
            <span className="pet-convo-participant-emoji">{infoA?.emoji || '🐾'}</span>
            <span className="pet-convo-participant-name" style={{ color: infoA?.color }}>
              {infoA?.name || petA}
            </span>
          </span>
          <span className="pet-convo-vs">↔</span>
          <span className="pet-convo-participant">
            <span className="pet-convo-participant-emoji">{infoB?.emoji || '🐾'}</span>
            <span className="pet-convo-participant-name" style={{ color: infoB?.color }}>
              {infoB?.name || petB}
            </span>
          </span>
          <span className={`pet-convo-status ${active ? 'active' : 'ended'}`}>
            {active ? '● 对话中...' : '🤖 对话已结束'}
          </span>
        </div>
      </div>

      {/* Messages */}
      <div className="pet-convo-messages">
        {messages.length === 0 && active && (
          <div className="pet-convo-empty">
            <span className="pet-convo-empty-icon">🔄</span>
            <p>宠物们正在对话中...</p>
          </div>
        )}
        {messages.map((msg) => {
          const isPetA = msg.petId === petA
          const info = getPetInfo(msg.petId)
          return (
            <PetBubble
              key={msg.id}
              message={msg}
              petInfo={info}
              isLeft={isPetA}
            />
          )
        })}
        <div ref={messagesEndRef} />
      </div>

      {/* Bottom status bar */}
      <div className={`pet-convo-footer ${active ? 'footer-active' : 'footer-ended'}`}>
        {active ? (
          <span className="pet-convo-footer-text">
            <span className="footer-dot" /> 对话进行中，宠物们正在交流...
          </span>
        ) : (
          <span className="pet-convo-footer-text" onClick={onClose} style={{ cursor: 'pointer' }}>
            点击关闭对话面板
          </span>
        )}
      </div>

      <style>{`
        .pet-convo-panel {
          position: fixed;
          right: 20px;
          top: 50%;
          transform: translateY(-50%);
          width: 420px;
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
          animation: petConvoSlideIn 0.3s ease;
          border: 1px solid rgba(255, 255, 255, 0.6);
        }

        @keyframes petConvoSlideIn {
          from { opacity: 0; transform: translateY(-50%) translateX(20px); }
          to { opacity: 1; transform: translateY(-50%) translateX(0); }
        }

        /* ---- Header ---- */
        .pet-convo-header {
          padding: 14px 16px 10px;
          border-bottom: 1px solid rgba(0, 0, 0, 0.06);
          background: rgba(255, 255, 255, 0.8);
          flex-shrink: 0;
        }

        .pet-convo-header-top {
          display: flex;
          align-items: center;
          justify-content: space-between;
          margin-bottom: 6px;
        }

        .pet-convo-title {
          display: flex;
          align-items: center;
          gap: 6px;
          font-size: 14px;
          font-weight: 600;
          color: #1f2937;
        }

        .pet-convo-topic {
          color: #6366f1;
          max-width: 260px;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }

        .pet-convo-close-btn {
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

        .pet-convo-close-btn:hover {
          background: rgba(0, 0, 0, 0.06);
          color: #4b5563;
        }

        .pet-convo-participants {
          display: flex;
          align-items: center;
          gap: 8px;
          flex-wrap: wrap;
        }

        .pet-convo-participant {
          display: flex;
          align-items: center;
          gap: 4px;
        }

        .pet-convo-participant-emoji {
          font-size: 18px;
        }

        .pet-convo-participant-name {
          font-size: 13px;
          font-weight: 500;
        }

        .pet-convo-vs {
          font-size: 14px;
          color: #d1d5db;
          font-weight: 300;
        }

        .pet-convo-status {
          font-size: 11px;
          font-weight: 500;
          padding: 2px 8px;
          border-radius: 10px;
          margin-left: auto;
        }

        .pet-convo-status.active {
          color: #22c55e;
          background: rgba(34, 197, 94, 0.1);
        }

        .pet-convo-status.ended {
          color: #9ca3af;
          background: rgba(0, 0, 0, 0.04);
        }

        /* ---- Messages ---- */
        .pet-convo-messages {
          flex: 1;
          overflow-y: auto;
          padding: 12px 16px;
          display: flex;
          flex-direction: column;
          gap: 10px;
        }

        .pet-convo-empty {
          flex: 1;
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          color: #9ca3af;
          gap: 8px;
        }

        .pet-convo-empty-icon {
          font-size: 32px;
        }

        .pet-convo-empty p {
          font-size: 14px;
        }

        /* ---- Individual message ---- */
        .pet-convo-message {
          display: flex;
          align-items: flex-end;
          gap: 8px;
          max-width: 80%;
        }

        .pet-convo-message.left {
          align-self: flex-start;
        }

        .pet-convo-message.right {
          align-self: flex-end;
          flex-direction: row-reverse;
        }

        .pet-convo-message-avatar {
          flex-shrink: 0;
        }

        .pet-convo-emoji {
          font-size: 22px;
          display: block;
        }

        .pet-convo-bubble {
          padding: 10px 14px;
          border-radius: 14px;
          font-size: 14px;
          line-height: 1.5;
          word-break: break-word;
          position: relative;
        }

        .bubble-left {
          background: #f3f4f6;
          color: #1f2937;
          border-bottom-left-radius: 4px;
        }

        .bubble-right {
          background: #6366f1;
          color: white;
          border-bottom-right-radius: 4px;
        }

        .pet-convo-bubble-name {
          font-size: 11px;
          font-weight: 600;
          margin-bottom: 4px;
          opacity: 0.8;
        }

        .bubble-right .pet-convo-bubble-name {
          color: rgba(255, 255, 255, 0.85) !important;
        }

        .pet-convo-bubble-text {
          white-space: pre-wrap;
        }

        .pet-convo-bubble-emotion {
          font-size: 11px;
          color: #9ca3af;
          margin-left: 6px;
        }

        .bubble-right .pet-convo-bubble-emotion {
          color: rgba(255, 255, 255, 0.7);
        }

        .pet-convo-bubble-time {
          font-size: 10px;
          margin-top: 4px;
          opacity: 0.5;
        }

        .bubble-right .pet-convo-bubble-time {
          text-align: right;
        }

        .bubble-left .pet-convo-bubble-time {
          text-align: left;
        }

        /* ---- Footer ---- */
        .pet-convo-footer {
          padding: 10px 16px;
          border-top: 1px solid rgba(0, 0, 0, 0.06);
          text-align: center;
          flex-shrink: 0;
          font-size: 12px;
        }

        .pet-convo-footer.footer-active {
          background: rgba(34, 197, 94, 0.05);
          color: #22c55e;
        }

        .pet-convo-footer.footer-ended {
          background: rgba(0, 0, 0, 0.02);
          color: #9ca3af;
        }

        .pet-convo-footer-text {
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 6px;
        }

        .footer-dot {
          display: inline-block;
          width: 6px;
          height: 6px;
          border-radius: 50%;
          background: #22c55e;
          animation: pulse 1.5s infinite;
        }

        @keyframes pulse {
          0%, 100% { opacity: 1; }
          50% { opacity: 0.3; }
        }
      `}</style>
    </div>
  )
}