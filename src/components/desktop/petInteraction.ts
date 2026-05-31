import type { PetMotionSnapshot } from './petMotion'

const ELIGIBLE_PHASES = new Set(['resting', 'patrolling'])

export function canPetsInteract(
  left: PetMotionSnapshot,
  right: PetMotionSnapshot,
  now: number,
  cooldownUntil: number,
  threshold = 110,
) {
  if (now < cooldownUntil) return false
  if (!ELIGIBLE_PHASES.has(left.phase) || !ELIGIBLE_PHASES.has(right.phase)) return false
  if (left.edge !== right.edge) return false

  return Math.hypot(
    left.position.x - right.position.x,
    left.position.y - right.position.y,
  ) <= threshold
}
