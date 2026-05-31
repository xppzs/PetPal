import type { Edge, Position } from './petMotion'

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

export function getAvatarScale(edge: Edge, direction: 1 | -1) {
  if (edge === 'left') {
    return { x: 1, y: direction === 1 ? -1 : 1 }
  }
  if (edge === 'right') {
    return { x: -1, y: direction === -1 ? -1 : 1 }
  }
  return {
    x: direction === -1 ? -1 : 1,
    y: 1,
  }
}
