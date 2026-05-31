import type { Edge, Position } from './petMotion'
import type { LineDogDefaultFacing } from './lineDogAnimations'

export interface PatrolBurst {
  direction: 1 | -1
  speed: number
  durationMs: number
}

type RandomSource = () => number

function randomBetween(min: number, max: number, random: RandomSource) {
  return min + (max - min) * random()
}

export function createPatrolBurst(
  random: RandomSource = Math.random,
): PatrolBurst {
  return {
    direction: random() >= 0.5 ? 1 : -1,
    speed: randomBetween(30, 70, random),
    durationMs: randomBetween(3000, 9000, random),
  }
}

export function createRestDuration(random: RandomSource = Math.random) {
  return randomBetween(2000, 8000, random)
}

export function hasExceededDragThreshold(
  start: Position,
  current: Position,
  threshold: number,
) {
  return Math.hypot(current.x - start.x, current.y - start.y) > threshold
}

export function getAvatarScale(
  edge: Edge,
  direction: 1 | -1,
  defaultFacing: LineDogDefaultFacing = 'right',
) {
  const facingScale = defaultFacing === 'left' ? -1 : 1
  if (edge === 'left') {
    return { x: facingScale, y: direction === 1 ? -1 : 1 }
  }
  if (edge === 'right') {
    return { x: -facingScale, y: direction === -1 ? -1 : 1 }
  }
  return {
    x: (direction === -1 ? -1 : 1) * facingScale,
    y: 1,
  }
}
