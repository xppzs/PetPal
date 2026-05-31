export type Edge = 'bottom' | 'right' | 'left'
export type MotionPhase =
  | 'resting'
  | 'patrolling'
  | 'dragged'
  | 'returning'
  | 'visiting_window'
  | 'interacting'

export interface Position {
  x: number
  y: number
}

export interface Viewport {
  width: number
  height: number
}

export interface MotionOptions {
  padding: number
  spriteSize: number
}

export interface EdgePlacement {
  position: Position
  edge: Edge
  rotation: number
  distance: number
}

export interface PetMotionSnapshot extends EdgePlacement {
  petId: string
  phase: MotionPhase
}

export const DEFAULT_MOTION_OPTIONS: MotionOptions = {
  padding: 8,
  spriteSize: 140,
}

function bounds(viewport: Viewport, options: MotionOptions) {
  const left = options.padding
  const top = options.padding
  const right = Math.max(left, viewport.width - options.spriteSize - options.padding)
  const bottom = Math.max(top, viewport.height - options.spriteSize - options.padding)

  return {
    left,
    top,
    right,
    bottom,
    width: right - left,
    height: bottom - top,
  }
}

export function perimeterLength(
  viewport: Viewport,
  options = DEFAULT_MOTION_OPTIONS,
) {
  const { width, height } = bounds(viewport, options)
  return width + 2 * height
}

export function normalizeDistance(distance: number, perimeter: number) {
  if (perimeter <= 0 || !Number.isFinite(distance)) return 0
  return ((distance % perimeter) + perimeter) % perimeter
}

export function placementAtDistance(
  distance: number,
  viewport: Viewport,
  options = DEFAULT_MOTION_OPTIONS,
): EdgePlacement {
  const box = bounds(viewport, options)
  const pathLength = perimeterLength(viewport, options)
  const normalized = Math.min(pathLength, Math.max(0, distance))

  if (normalized < box.height) {
    return {
      position: { x: box.left, y: box.top + normalized },
      edge: 'left',
      rotation: 0,
      distance: normalized,
    }
  }

  if (normalized < box.height + box.width) {
    return {
      position: { x: box.left + normalized - box.height, y: box.bottom },
      edge: 'bottom',
      rotation: 0,
      distance: normalized,
    }
  }

  return {
    position: {
      x: box.right,
      y: box.bottom - (normalized - box.height - box.width),
    },
    edge: 'right',
    rotation: 0,
    distance: normalized,
  }
}

export function advanceDistance(
  distance: number,
  amount: number,
  direction: 1 | -1,
  pathLength: number,
) {
  if (pathLength <= 0 || !Number.isFinite(distance) || !Number.isFinite(amount)) {
    return { distance: 0, direction }
  }

  const rawDistance = distance + amount * direction
  if (rawDistance >= 0 && rawDistance <= pathLength) {
    return { distance: rawDistance, direction }
  }

  const period = pathLength * 2
  const wrapped = normalizeDistance(rawDistance, period)
  const nextDistance = wrapped <= pathLength ? wrapped : period - wrapped

  // At an endpoint, retain the incoming direction until the next frame crosses it.
  const endpointSampleOffset = Math.sign(amount * direction) * pathLength * 1e-9
  const directionSample = normalizeDistance(rawDistance - endpointSampleOffset, period)
  const extensionDirection = directionSample < pathLength ? 1 : -1

  return {
    distance: nextDistance,
    direction: (extensionDirection * direction) as 1 | -1,
  }
}

export function clampPosition(
  position: Position,
  viewport: Viewport,
  options = DEFAULT_MOTION_OPTIONS,
): Position {
  const box = bounds(viewport, options)
  return {
    x: Math.min(box.right, Math.max(box.left, position.x)),
    y: Math.min(box.bottom, Math.max(box.top, position.y)),
  }
}

export function nearestPerimeterPoint(
  position: Position,
  viewport: Viewport,
  options = DEFAULT_MOTION_OPTIONS,
): EdgePlacement {
  const box = bounds(viewport, options)
  const point = clampPosition(position, viewport, options)
  const candidates = [
    {
      position: { x: point.x, y: box.bottom },
      edge: 'bottom' as const,
      rotation: 0,
      distance: box.height + point.x - box.left,
      gap: Math.abs(point.y - box.bottom),
    },
    {
      position: { x: box.right, y: point.y },
      edge: 'right' as const,
      rotation: 0,
      distance: box.height + box.width + box.bottom - point.y,
      gap: Math.abs(point.x - box.right),
    },
    {
      position: { x: box.left, y: point.y },
      edge: 'left' as const,
      rotation: 0,
      distance: point.y - box.top,
      gap: Math.abs(point.x - box.left),
    },
  ]
  const nearest = candidates.reduce((best, candidate) =>
    candidate.gap < best.gap ? candidate : best
  )
  const { gap: _gap, ...placement } = nearest
  return placement
}

export function lerpPosition(from: Position, to: Position, amount: number): Position {
  const clamped = Math.min(1, Math.max(0, amount))
  return {
    x: from.x + (to.x - from.x) * clamped,
    y: from.y + (to.y - from.y) * clamped,
  }
}
