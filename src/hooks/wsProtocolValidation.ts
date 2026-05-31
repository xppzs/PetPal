import type { EmotionState, ServerMessage } from '../types/wsProtocol'

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null
}

function hasStrings(value: Record<string, unknown>, fields: string[]) {
  return fields.every((field) => typeof value[field] === 'string')
}

function isEmotionState(value: unknown): value is EmotionState {
  if (!isRecord(value)) return false

  return [
    'valence',
    'arousal',
    'dominance',
    'trust',
    'energy',
  ].every((field) => typeof value[field] === 'number')
    && typeof value.primaryEmotion === 'string'
}

export function isServerMessage(value: unknown): value is ServerMessage {
  if (!isRecord(value) || typeof value.type !== 'string') return false

  switch (value.type) {
    case 'pet_speak':
      return hasStrings(value, ['petId', 'text', 'emotion'])
    case 'pet_action':
      return hasStrings(value, ['petId', 'action'])
    case 'emotion_update':
      return typeof value.petId === 'string' && isEmotionState(value.emotion)
    case 'pet_conversation_start':
      return Array.isArray(value.participants)
        && value.participants.every((participant) => typeof participant === 'string')
        && typeof value.topic === 'string'
    case 'pet_conversation_turn':
      return hasStrings(value, ['from', 'to', 'text', 'emotion'])
    case 'pet_conversation_end':
      return typeof value.summary === 'string'
    case 'protocol_error':
    case 'server_error':
      return typeof value.message === 'string'
    default:
      return false
  }
}
