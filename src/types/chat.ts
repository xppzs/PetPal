export interface ChatMessage {
  id: string
  petId: string
  sender: 'user' | 'pet'
  text: string
  emotion?: string
  timestamp: number
  targetPetId?: string  // For inter-pet conversations
}

export interface Conversation {
  id: string
  petId: string
  messages: ChatMessage[]
  startedAt: number
  endedAt?: number
  summary?: string
}
