// WebSocket protocol message types

// Client -> Server
export interface UserMessage {
  type: 'user_message'
  petId: string
  text: string
}

export interface UserAction {
  type: 'user_action'
  petId: string
  action: 'pet' | 'feed' | 'play' | 'drag'
}

export interface TriggerPetConvo {
  type: 'trigger_pet_convo'
  topic?: string
}

export type ClientMessage = UserMessage | UserAction | TriggerPetConvo

// Server -> Client
export interface PetSpeak {
  type: 'pet_speak'
  petId: string
  text: string
  emotion: string
}

export interface PetAction {
  type: 'pet_action'
  petId: string
  action: string
  params?: Record<string, unknown>
}

export interface EmotionUpdate {
  type: 'emotion_update'
  petId: string
  emotion: EmotionState
}

export interface PetConversationStart {
  type: 'pet_conversation_start'
  participants: string[]
  topic: string
}

export interface PetConversationTurn {
  type: 'pet_conversation_turn'
  from: string
  to: string
  text: string
  emotion: string
}

export interface PetConversationEnd {
  type: 'pet_conversation_end'
  summary: string
}

export interface ProtocolError {
  type: 'protocol_error'
  message: string
}

export interface ServerError {
  type: 'server_error'
  message: string
}

export type ServerMessage =
  | PetSpeak
  | PetAction
  | EmotionUpdate
  | PetConversationStart
  | PetConversationTurn
  | PetConversationEnd
  | ProtocolError
  | ServerError

// Emotion state
export interface EmotionState {
  valence: number   // -1.0 (sad) to +1.0 (happy)
  arousal: number   // 0.0 (calm) to 1.0 (excited)
  dominance: number // 0.0 (submissive) to 1.0 (dominant)
  trust: number     // 0.0 (distrustful) to 1.0 (trustful)
  energy: number    // 0.0 (tired) to 1.0 (energetic)
  primaryEmotion: string // e.g. "happy", "sad", "neutral"
}
