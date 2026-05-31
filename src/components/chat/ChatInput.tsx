import React, { useState, useRef } from 'react'
import { STTButton } from './STTButton'

interface ChatInputProps {
  onSend: (text: string) => void
  placeholder?: string
}

export const ChatInput: React.FC<ChatInputProps> = ({ onSend, placeholder }) => {
  const [text, setText] = useState('')
  const inputRef = useRef<HTMLInputElement>(null)

  const handleSend = () => {
    const trimmed = text.trim()
    if (!trimmed) return
    onSend(trimmed)
    setText('')
    inputRef.current?.focus()
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const handleTranscript = (transcript: string) => {
    setText((prev) => {
      // If there's existing text, append with space; otherwise replace
      const separator = prev.trim() ? ' ' : ''
      return prev + separator + transcript
    })
    // Focus input after receiving transcript
    inputRef.current?.focus()
  }

  return (
    <div className="chat-input-container">
      <div className="chat-input-wrapper">
        <input
          ref={inputRef}
          className="chat-input"
          type="text"
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={placeholder || '输入消息...'}
        />
        <STTButton onTranscript={handleTranscript} />
        <button
          className="chat-send-btn"
          onClick={handleSend}
          disabled={!text.trim()}
          title="发送"
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <line x1="22" y1="2" x2="11" y2="13" />
            <polygon points="22 2 15 22 11 13 2 9 22 2" />
          </svg>
        </button>
      </div>

      <style>{`
        .chat-input-container {
          padding: 12px 16px;
          border-top: 1px solid rgba(0, 0, 0, 0.06);
          background: rgba(255, 255, 255, 0.8);
        }

        .chat-input-wrapper {
          display: flex;
          align-items: center;
          gap: 8px;
          background: #f3f4f6;
          border-radius: 12px;
          padding: 4px 4px 4px 14px;
          transition: box-shadow 0.2s;
        }

        .chat-input-wrapper:focus-within {
          box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.3);
          background: white;
        }

        .chat-input {
          flex: 1;
          border: none;
          outline: none;
          background: transparent;
          font-size: 14px;
          color: #1f2937;
          font-family: inherit;
        }

        .chat-input::placeholder {
          color: #9ca3af;
        }

        .chat-send-btn {
          width: 36px;
          height: 36px;
          border: none;
          border-radius: 10px;
          background: #6366f1;
          color: white;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          flex-shrink: 0;
          transition: all 0.2s;
        }

        .chat-send-btn:hover:not(:disabled) {
          background: #4f46e5;
          transform: scale(1.05);
        }

        .chat-send-btn:disabled {
          background: #d1d5db;
          cursor: not-allowed;
        }
      `}</style>
    </div>
  )
}
