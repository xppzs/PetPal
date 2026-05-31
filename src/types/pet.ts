import { EmotionState } from './wsProtocol'

export interface PetAppearance {
  primaryColor: string
  secondaryColor: string
  accessories: string[]
  size: 'small' | 'medium' | 'large'
  emoji: string
}

export interface PetPersonality {
  traits: {
    openness: number
    conscientiousness: number
    extraversion: number
    agreeableness: number
    neuroticism: number
  }
  values: string[]
  quirks: string[]
  likes: string[]
  dislikes: string[]
}

export interface PetVoice {
  ttsProvider: string
  voiceId: string
  pitch: number
  speed: number
}

export interface PetCharacter {
  petId: string
  name: string
  animalType: 'cat' | 'dog' | 'rabbit' | 'fox' | 'panda' | 'owl'
  personalityArchetype: string
  appearance: PetAppearance
  personality: PetPersonality
  voice: PetVoice
  initialEmotion: Omit<EmotionState, 'primaryEmotion'>
}

export type PetAgentState =
  | 'idle'
  | 'observing'
  | 'interacting_user'
  | 'interacting_pet'
  | 'thinking'

export interface PetState {
  petId: string
  name: string
  animalType: string
  agentState: PetAgentState
  emotion: EmotionState
  currentSpeech: string | null
  position: { x: number; y: number }
}
