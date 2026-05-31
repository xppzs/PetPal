import React, { useState, useCallback, useEffect, useRef } from 'react'
import { sttManager } from '../../services/sttManager'

type STTVisualState = 'idle' | 'listening' | 'processing'

interface STTButtonProps {
  onTranscript: (text: string) => void
  disabled?: boolean
}

export const STTButton: React.FC<STTButtonProps> = ({ onTranscript, disabled = false }) => {
  const [visualState, setVisualState] = useState<STTVisualState>('idle')
  const mountedRef = useRef(true)

  useEffect(() => {
    return () => {
      mountedRef.current = false
    }
  }, [])

  const handleClick = useCallback(async () => {
    if (visualState === 'listening') {
      // Stop listening
      sttManager.stopListening()
      return
    }

    if (!sttManager.isSupported()) {
      console.warn('Speech recognition not supported in this browser')
      return
    }

    setVisualState('listening')

    try {
      const transcript = await sttManager.startListening('zh-CN')
      if (!mountedRef.current) return
      setVisualState('idle')
      const trimmed = transcript.trim()
      if (trimmed) {
        onTranscript(trimmed)
      }
    } catch (error) {
      if (!mountedRef.current) return
      console.error('STT error:', error)
      setVisualState('idle')
    }
  }, [visualState, onTranscript])

  const isDisabled = disabled || visualState === 'processing'
  const supported = sttManager.isSupported()

  const buttonLabel =
    visualState === 'idle'
      ? '语音输入'
      : visualState === 'listening'
        ? '点击停止录音'
        : '处理中...'

  return (
    <button
      className={`stt-btn stt-btn--${visualState}`}
      onClick={handleClick}
      disabled={isDisabled || !supported}
      title={supported ? buttonLabel : '浏览器不支持语音识别'}
      type="button"
    >
      {visualState === 'idle' && <span className="stt-icon">🎤</span>}
      {visualState === 'listening' && <span className="stt-icon stt-icon--recording">🔴</span>}
      {visualState === 'processing' && <span className="stt-icon">⏳</span>}

      <style>{`
        .stt-btn {
          width: 36px;
          height: 36px;
          border: none;
          border-radius: 10px;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          flex-shrink: 0;
          transition: all 0.2s;
          background: #e5e7eb;
          font-size: 16px;
          line-height: 1;
          padding: 0;
        }

        .stt-btn:hover:not(:disabled) {
          transform: scale(1.05);
        }

        .stt-btn:disabled {
          opacity: 0.4;
          cursor: not-allowed;
        }

        .stt-btn--idle {
          background: #e5e7eb;
        }

        .stt-btn--idle:hover:not(:disabled) {
          background: #d1d5db;
        }

        .stt-btn--listening {
          background: #fee2e2;
          animation: stt-pulse 1.5s ease-in-out infinite;
        }

        .stt-btn--listening:hover {
          background: #fecaca;
        }

        .stt-btn--processing {
          background: #fef3c7;
        }

        .stt-icon {
          display: inline-flex;
          align-items: center;
          justify-content: center;
        }

        .stt-icon--recording {
          animation: stt-blink 1s step-end infinite;
        }

        @keyframes stt-pulse {
          0%, 100% {
            box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.4);
          }
          50% {
            box-shadow: 0 0 0 8px rgba(239, 68, 68, 0);
          }
        }

        @keyframes stt-blink {
          50% {
            opacity: 0.4;
          }
        }
      `}</style>
    </button>
  )
}

export default STTButton