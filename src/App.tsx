import React, { useCallback, useEffect, useRef, useState } from 'react'
import { DesktopCanvas } from './components/desktop/DesktopCanvas'
import { ChatPanel } from './components/chat/ChatPanel'
import { SettingsPanel } from './components/settings/SettingsPanel'
import { preloadLineDogAnimations } from './components/desktop/lineDogAnimations'
import { useWebSocket } from './hooks/useWebSocket'
import { usePetStore } from './stores/petStore'
import { useChatStore } from './stores/chatStore'

const App: React.FC = () => {
  const [chatOpen, setChatOpen] = useState(false)
  const [settingsOpen, setSettingsOpen] = useState(false)
  const [toolbarVisible, setToolbarVisible] = useState(false)
  const [activePetId, setActivePetId] = useState<string | null>(null)
  const toolbarHideTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const interactivePanelOpenRef = useRef(false)
  const { sendMessage, lastMessage } = useWebSocket()
  const pets = usePetStore((s) => s.pets)
  const addMessage = useChatStore((s) => s.addMessage)
  const chatMessages = useChatStore((s) => s.messages)
  const setPetEmotion = usePetStore((s) => s.setPetEmotion)
  const setPetReply = usePetStore((s) => s.setPetReply)
  const startPetConversation = useChatStore((s) => s.startPetConversation)
  const endPetConversation = useChatStore((s) => s.endPetConversation)
  const petNames = Object.fromEntries(pets.map((pet) => [pet.petId, pet.name]))

  const showToolbar = useCallback(() => {
    if (toolbarHideTimerRef.current) {
      clearTimeout(toolbarHideTimerRef.current)
      toolbarHideTimerRef.current = null
    }
    setToolbarVisible(true)
    window.electronAPI?.setIgnoreMouseEvents(false)
  }, [])

  const scheduleToolbarHide = useCallback(() => {
    if (toolbarHideTimerRef.current) {
      clearTimeout(toolbarHideTimerRef.current)
    }
    toolbarHideTimerRef.current = setTimeout(() => {
      setToolbarVisible(false)
      if (!interactivePanelOpenRef.current) {
        window.electronAPI?.setIgnoreMouseEvents(true)
      }
    }, 2000)
  }, [])

  useEffect(() => {
    interactivePanelOpenRef.current = chatOpen || settingsOpen
  }, [chatOpen, settingsOpen])

  useEffect(() => {
    return window.electronAPI?.onOpenSettings?.(() => setSettingsOpen(true))
  }, [])

  useEffect(() => {
    preloadLineDogAnimations()
  }, [])

  useEffect(() => () => {
    if (toolbarHideTimerRef.current) {
      clearTimeout(toolbarHideTimerRef.current)
    }
  }, [])

  // Handle incoming WebSocket messages
  useEffect(() => {
    if (!lastMessage) return

    switch (lastMessage.type) {
      case 'pet_reply': {
        addMessage({
          id: crypto.randomUUID(),
          petId: lastMessage.petId,
          sender: 'pet',
          text: lastMessage.text,
          emotion: lastMessage.emotion,
          timestamp: Date.now(),
        })
        setPetReply(lastMessage.petId, lastMessage.text)
        break
      }
      case 'emotion_update': {
        setPetEmotion(lastMessage.petId, lastMessage.emotion)
        break
      }
      case 'pet_conversation_start': {
        const convoId = startPetConversation(
          lastMessage.participants,
          lastMessage.topic
        )
        void convoId
        break
      }
      case 'pet_conversation_turn': {
        addMessage({
          id: crypto.randomUUID(),
          petId: lastMessage.from,
          sender: 'pet',
          text: lastMessage.text,
          emotion: lastMessage.emotion,
          timestamp: Date.now(),
          targetPetId: lastMessage.to,
        })
        setPetReply(lastMessage.from, lastMessage.text)
        // Also add to the active conversation if there is one
        const activeConvo = useChatStore.getState().getActiveConversation()
        if (activeConvo) {
          useChatStore.getState().addPetConversationTurn(
            activeConvo.id,
            lastMessage.from,
            lastMessage.to,
            lastMessage.text,
            lastMessage.emotion
          )
        }
        break
      }
      case 'pet_conversation_end': {
        const activeConversation = useChatStore.getState().getActiveConversation()
        if (activeConversation) {
          endPetConversation(activeConversation.id)
        }
        break
      }
      case 'protocol_error': {
        console.warn(`[WS] Protocol error: ${lastMessage.message}`)
        break
      }
      case 'server_error': {
        console.warn(`[WS] Server error: ${lastMessage.message}`)
        break
      }
    }
  }, [
    lastMessage,
    addMessage,
    setPetEmotion,
    setPetReply,
    startPetConversation,
    endPetConversation,
  ])

  // Send a user message to the backend
  const handleSendMessage = (text: string) => {
    if (!activePetId) return
    sendMessage({ type: 'user_message', petId: activePetId, text })
    addMessage({
      id: crypto.randomUUID(),
      petId: activePetId,
      sender: 'user',
      text,
      timestamp: Date.now(),
    })
  }

  // Handle pet click
  const handlePetClick = (petId: string) => {
    setActivePetId(petId)
    setChatOpen(true)
    sendMessage({ type: 'user_action', petId, action: 'pet' })
  }

  const handlePetsMeet = useCallback(() => {
    sendMessage({ type: 'trigger_pet_convo' })
  }, [sendMessage])

  return (
    <div className="app-container">
      {/* Desktop pets area */}
      <DesktopCanvas
        pets={pets}
        onPetClick={handlePetClick}
        onPetsMeet={handlePetsMeet}
      />

      <div
        className="toolbar-hotspot"
        onMouseEnter={showToolbar}
        onMouseLeave={scheduleToolbarHide}
      />

      <div
        className={`floating-toolbar ${toolbarVisible ? 'visible' : ''}`}
        onMouseEnter={showToolbar}
        onMouseLeave={scheduleToolbarHide}
      >
        <button className="toolbar-btn" onClick={() => setSettingsOpen(true)} title="设置">
          ⚙️
        </button>
        <button className="toolbar-btn" onClick={() => sendMessage({ type: 'trigger_pet_convo' })} title="让宠物聊天">
          💬
        </button>
        <button className="toolbar-btn" onClick={() => window.electronAPI?.minimizeWindow()} title="最小化">
          ➖
        </button>
      </div>

      {/* Chat sidebar */}
      {chatOpen && activePetId && (
        <ChatPanel
          petId={activePetId}
          petName={pets.find((p) => p.petId === activePetId)?.name ?? 'Pet'}
          petNames={petNames}
          messages={chatMessages[activePetId] ?? []}
          onSend={handleSendMessage}
          onClose={() => setChatOpen(false)}
        />
      )}

      {/* Settings panel */}
      {settingsOpen && (
        <SettingsPanel onClose={() => setSettingsOpen(false)} />
      )}

      <style>{`
        .toolbar-hotspot {
          position: fixed;
          top: 0;
          left: 0;
          width: 28px;
          height: 28px;
          pointer-events: auto;
          z-index: 99;
        }

        .floating-toolbar {
          position: fixed;
          top: 12px;
          left: 12px;
          display: flex;
          gap: 6px;
          padding: 6px;
          background: rgba(255, 255, 255, 0.85);
          backdrop-filter: blur(12px);
          border-radius: 12px;
          box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
          z-index: 100;
          pointer-events: auto;
          opacity: 0;
          visibility: hidden;
          transform: translateY(-8px);
          transition: opacity 0.2s ease, transform 0.2s ease, visibility 0.2s;
        }

        .floating-toolbar.visible {
          opacity: 1;
          visibility: visible;
          transform: translateY(0);
        }

        .toolbar-btn {
          width: 36px;
          height: 36px;
          border: none;
          border-radius: 8px;
          background: transparent;
          cursor: pointer;
          font-size: 16px;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: all 0.2s;
        }

        .toolbar-btn:hover {
          background: rgba(99, 102, 241, 0.1);
          transform: scale(1.1);
        }

        .toolbar-btn:active {
          transform: scale(0.95);
        }
      `}</style>
    </div>
  )
}

export default App
