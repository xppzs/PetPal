import type { MotionPhase } from './petMotion'

export type PetExpressionOverlay =
  | 'excited'
  | 'sleepy'
  | 'anxious'
  | 'angry'
  | 'bored'

const SUPPORTED_OVERLAYS = new Set<PetExpressionOverlay>([
  'excited',
  'sleepy',
  'anxious',
  'angry',
  'bored',
])

export function getPetExpressionOverlay(
  primaryEmotion: string,
  motionPhase: MotionPhase,
): PetExpressionOverlay | null {
  if (motionPhase === 'dragged' || motionPhase === 'interacting') return null
  return SUPPORTED_OVERLAYS.has(primaryEmotion as PetExpressionOverlay)
    ? primaryEmotion as PetExpressionOverlay
    : null
}
