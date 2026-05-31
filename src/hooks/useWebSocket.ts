import { useState, useEffect, useRef, useCallback } from 'react'
import { ClientMessage, ServerMessage } from '../types/wsProtocol'
import {
  calculateReconnectDelay,
  enqueueBounded,
  flushQueuedMessages,
} from './webSocketQueue'
import { isServerMessage } from './wsProtocolValidation'

interface UseWebSocketOptions {
  url?: string
  autoReconnect?: boolean
  reconnectInterval?: number
}

interface UseWebSocketReturn {
  isConnected: boolean
  sendMessage: (message: ClientMessage) => void
  lastMessage: ServerMessage | null
}

export function useWebSocket(options: UseWebSocketOptions = {}): UseWebSocketReturn {
  const electronBackendUrl = window.electronAPI?.getBackendUrl()
  const {
    url = electronBackendUrl ?? 'ws://127.0.0.1:8765/ws',
    autoReconnect = true,
    reconnectInterval = 3000,
  } = options

  const [isConnected, setIsConnected] = useState(false)
  const [lastMessage, setLastMessage] = useState<ServerMessage | null>(null)
  const wsRef = useRef<WebSocket | null>(null)
  const reconnectTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const reconnectAttemptRef = useRef(0)
  const disposedRef = useRef(false)
  const connectRef = useRef<() => void>(() => {})
  const pendingMessagesRef = useRef<ClientMessage[]>([])

  const scheduleReconnect = useCallback(() => {
    if (!autoReconnect || disposedRef.current || reconnectTimerRef.current) {
      return
    }
    const delay = calculateReconnectDelay(
      reconnectAttemptRef.current,
      reconnectInterval,
    )
    reconnectAttemptRef.current += 1
    reconnectTimerRef.current = setTimeout(() => {
      reconnectTimerRef.current = null
      connectRef.current()
    }, delay)
  }, [autoReconnect, reconnectInterval])

  const connect = useCallback(() => {
    if (disposedRef.current) return
    if (
      wsRef.current?.readyState === WebSocket.OPEN
      || wsRef.current?.readyState === WebSocket.CONNECTING
    ) {
      return
    }

    try {
      const ws = new WebSocket(url)
      wsRef.current = ws

      ws.onopen = () => {
        if (disposedRef.current || wsRef.current !== ws) {
          ws.close()
          return
        }
        console.log('[WS] Connected')
        setIsConnected(true)
        reconnectAttemptRef.current = 0
        if (reconnectTimerRef.current) {
          clearTimeout(reconnectTimerRef.current)
          reconnectTimerRef.current = null
        }
        pendingMessagesRef.current = flushQueuedMessages(
          pendingMessagesRef.current,
          (message) => ws.send(JSON.stringify(message)),
        )
        if (pendingMessagesRef.current.length > 0) {
          console.warn('[WS] Queue flush interrupted; retrying after reconnect')
          ws.close()
        }
      }

      ws.onmessage = (event) => {
        if (disposedRef.current || wsRef.current !== ws) return
        try {
          const data: unknown = JSON.parse(event.data)
          if (!isServerMessage(data)) {
            throw new Error('Invalid server message')
          }
          setLastMessage(data)
        } catch (err) {
          console.error('[WS] Failed to parse message:', err)
        }
      }

      ws.onclose = () => {
        if (wsRef.current !== ws) return
        console.log('[WS] Disconnected')
        setIsConnected(false)
        wsRef.current = null
        scheduleReconnect()
      }

      ws.onerror = (err) => {
        console.error('[WS] Error:', err)
        ws.close()
      }
    } catch (err) {
      console.error('[WS] Failed to connect:', err)
      scheduleReconnect()
    }
  }, [scheduleReconnect, url])

  connectRef.current = connect

  useEffect(() => {
    disposedRef.current = false
    connect()

    return () => {
      disposedRef.current = true
      if (reconnectTimerRef.current) {
        clearTimeout(reconnectTimerRef.current)
        reconnectTimerRef.current = null
      }
      const ws = wsRef.current
      wsRef.current = null
      ws?.close()
    }
  }, [connect])

  const sendMessage = useCallback((message: ClientMessage) => {
    const ws = wsRef.current
    if (ws?.readyState === WebSocket.OPEN) {
      try {
        ws.send(JSON.stringify(message))
        return
      } catch (err) {
        console.error('[WS] Send failed; queueing message:', err)
        ws.close()
      }
    }

    pendingMessagesRef.current = enqueueBounded(
      pendingMessagesRef.current,
      message,
    )
    console.warn('[WS] Message queued until the backend reconnects')
  }, [])

  return { isConnected, sendMessage, lastMessage }
}
