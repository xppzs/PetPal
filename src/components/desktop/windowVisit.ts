import type { Position, Viewport } from './petMotion'

interface WindowBounds {
  x: number
  y: number
  width: number
  height: number
}

type RandomSource = () => number

const SPRITE_SIZE = 140
const VIEWPORT_PADDING = 8
const MIN_VISIT_WINDOW_SIZE = 120

export function shouldAttemptWindowVisit(random: RandomSource = Math.random) {
  return random() < 0.25
}

export function isWindowVisitProbeDue(now: number, nextProbeAt: number) {
  return now >= nextProbeAt
}

export function createWindowVisitDuration(random: RandomSource = Math.random) {
  return 2000 + 3000 * random()
}

export function createWindowVisitTarget(
  windowBounds: WindowBounds,
  viewport: Viewport,
): Position | null {
  if (
    windowBounds.width < MIN_VISIT_WINDOW_SIZE
    || windowBounds.height < MIN_VISIT_WINDOW_SIZE
  ) {
    return null
  }

  const maxX = Math.max(VIEWPORT_PADDING, viewport.width - SPRITE_SIZE - VIEWPORT_PADDING)
  const maxY = Math.max(VIEWPORT_PADDING, viewport.height - SPRITE_SIZE - VIEWPORT_PADDING)
  const centeredX = windowBounds.x + (windowBounds.width - SPRITE_SIZE) / 2
  const bottomY = windowBounds.y + windowBounds.height + VIEWPORT_PADDING

  return {
    x: Math.min(maxX, Math.max(VIEWPORT_PADDING, centeredX)),
    y: Math.min(maxY, Math.max(VIEWPORT_PADDING, bottomY)),
  }
}
