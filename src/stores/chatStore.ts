import { create } from 'zustand'
import { ChatMessage } from '../types/chat'
import { appendBounded, upsertBoundedRecord } from './chatHistory'

const MAX_CHAT_MESSAGES_PER_PET = 200
const MAX_PET_CONVERSATIONS = 30
const MAX_PET_CONVERSATION_MESSAGES = 50

export interface PetConversation {
  id: string
  participants: string[]
  topic: string
  messages: ChatMessage[]
  active: boolean
}

interface ChatStore {
  messages: Record<string, ChatMessage[]>  // petId -> messages

  addMessage: (message: ChatMessage) => void
  getMessages: (petId: string) => ChatMessage[]
  clearMessages: (petId: string) => void
  getAllMessages: () => ChatMessage[]

  // Pet conversation state
  petConversations: Record<string, PetConversation>
  startPetConversation: (participants: string[], topic: string) => string
  addPetConversationTurn: (conversationId: string, from: string, to: string, text: string, emotion: string) => void
  endPetConversation: (conversationId: string) => void
  getActiveConversation: () => PetConversation | null
}

export const useChatStore = create<ChatStore>((set, get) => ({
  messages: {},

  addMessage: (message) => {
    set((state) => ({
      messages: {
        ...state.messages,
        [message.petId]: appendBounded(
          state.messages[message.petId] || [],
          message,
          MAX_CHAT_MESSAGES_PER_PET,
        ),
      },
    }))
  },

  getMessages: (petId) => {
    return get().messages[petId] || []
  },

  clearMessages: (petId) => {
    set((state) => {
      const newMessages = { ...state.messages }
      delete newMessages[petId]
      return { messages: newMessages }
    })
  },

  getAllMessages: () => {
    const allMessages = get().messages
    return Object.values(allMessages).flat()
  },

  // Pet conversation state
  petConversations: {},

  startPetConversation: (participants, topic) => {
    const id = crypto.randomUUID()
    set((state) => ({
      petConversations: upsertBoundedRecord(state.petConversations, {
        id,
        participants,
        topic,
        messages: [],
        active: true,
      }, MAX_PET_CONVERSATIONS),
    }))
    return id
  },

  addPetConversationTurn: (conversationId, from, to, text, emotion) => {
    set((state) => {
      const convo = state.petConversations[conversationId]
      if (!convo || !convo.active) return state
      const message: ChatMessage = {
        id: crypto.randomUUID(),
        petId: from,
        sender: 'pet',
        text,
        emotion: emotion || undefined,
        timestamp: Date.now(),
        targetPetId: to,
      }
      return {
        petConversations: {
          ...state.petConversations,
          [conversationId]: {
            ...convo,
            messages: appendBounded(
              convo.messages,
              message,
              MAX_PET_CONVERSATION_MESSAGES,
            ),
          },
        },
      }
    })
  },

  endPetConversation: (conversationId) => {
    set((state) => {
      const convo = state.petConversations[conversationId]
      if (!convo) return state
      return {
        petConversations: {
          ...state.petConversations,
          [conversationId]: {
            ...convo,
            active: false,
          },
        },
      }
    })
  },

  getActiveConversation: () => {
    const conversations = get().petConversations
    return Object.values(conversations).find((c) => c.active) ?? null
  },
}))
