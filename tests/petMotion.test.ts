import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import test from 'node:test'
import {
  advanceDistance,
  clampPosition,
  nearestPerimeterPoint,
  normalizeDistance,
  placementAtDistance,
} from '../src/components/desktop/petMotion.ts'
import { canPetsInteract } from '../src/components/desktop/petInteraction.ts'

const viewport = { width: 500, height: 400 }
const options = { padding: 10, spriteSize: 100 }

test('places a pet on each edge with the matching rotation', () => {
  assert.deepEqual(placementAtDistance(0, viewport, options), {
    position: { x: 10, y: 10 }, edge: 'left', rotation: 0, distance: 0,
  })
  assert.equal(placementAtDistance(280, viewport, options).edge, 'bottom')
  assert.equal(placementAtDistance(660, viewport, options).edge, 'right')
  assert.equal(placementAtDistance(940, viewport, options).edge, 'right')
})

test('normalizes wrapped distances for compatibility helpers', () => {
  assert.equal(normalizeDistance(-1, 10), 9)
  assert.equal(normalizeDistance(11, 10), 1)
})

test('reverses direction at the top of either side without crossing the top edge', () => {
  assert.deepEqual(advanceDistance(938, 5, 1, 940), {
    distance: 937,
    direction: -1,
  })
  assert.deepEqual(advanceDistance(2, 5, -1, 940), {
    distance: 3,
    direction: 1,
  })
})

test('reflects extremely large patrol steps without an unbounded loop', () => {
  const script = `
    import { advanceDistance } from './src/components/desktop/petMotion.ts'
    console.log(JSON.stringify(advanceDistance(3, 1_000_000_000_000, 1, 940)))
  `
  const result = spawnSync(
    process.execPath,
    ['--no-warnings', '--input-type=module', '--eval', script],
    {
      cwd: process.cwd(),
      encoding: 'utf8',
      timeout: 500,
    },
  )

  assert.equal(result.signal, null, result.stderr || 'advanceDistance timed out')
  assert.equal(result.status, 0, result.stderr)
  assert.deepEqual(JSON.parse(result.stdout), {
    distance: 717,
    direction: -1,
  })
})

test('constant-time reflections match the bounded reference behavior', () => {
  const reflectWithLoop = (
    distance: number,
    amount: number,
    direction: 1 | -1,
    pathLength: number,
  ) => {
    let nextDistance = distance + amount * direction
    let nextDirection = direction
    while (nextDistance < 0 || nextDistance > pathLength) {
      if (nextDistance < 0) {
        nextDistance = -nextDistance
        nextDirection = 1
      }
      if (nextDistance > pathLength) {
        nextDistance = pathLength * 2 - nextDistance
        nextDirection = -1
      }
    }
    return { distance: nextDistance, direction: nextDirection }
  }

  for (const distance of [0, 1, 100, 939, 940]) {
    for (const amount of [0, 1, 5, 939, 940, 941, 1880, 5000]) {
      for (const direction of [1, -1] as const) {
        assert.deepEqual(
          advanceDistance(distance, amount, direction, 940),
          reflectWithLoop(distance, amount, direction, 940),
          `distance=${distance}, amount=${amount}, direction=${direction}`,
        )
      }
    }
  }
})

test('finds the nearest edge after a drag release', () => {
  assert.deepEqual(nearestPerimeterPoint({ x: 200, y: 270 }, viewport, options), {
    position: { x: 200, y: 290 }, edge: 'bottom', rotation: 0, distance: 470,
  })
})

test('never returns the top edge after a drag release', () => {
  const placement = nearestPerimeterPoint({ x: 250, y: 10 }, viewport, options)
  assert.notEqual(placement.edge, 'top')
})

test('clamps dragged pets inside the visible viewport', () => {
  assert.deepEqual(clampPosition({ x: -20, y: 900 }, viewport, options), {
    x: 10, y: 290,
  })
})

const snapshot = (
  petId: string,
  x: number,
  phase: 'resting' | 'patrolling' | 'dragged' | 'returning' | 'interacting' = 'patrolling',
) => ({
  petId,
  position: { x, y: 290 },
  edge: 'bottom' as const,
  rotation: 0,
  distance: 280 + x - 10,
  phase,
})

test('allows nearby edge pets to interact outside cooldown', () => {
  assert.equal(canPetsInteract(snapshot('a', 100), snapshot('b', 170), 1000, 500), true)
})

test('blocks meetings during cooldown and drag recovery', () => {
  assert.equal(canPetsInteract(snapshot('a', 100), snapshot('b', 170), 400, 500), false)
  assert.equal(canPetsInteract(snapshot('a', 100, 'dragged'), snapshot('b', 170), 1000, 500), false)
  assert.equal(canPetsInteract(snapshot('a', 100, 'returning'), snapshot('b', 170), 1000, 500), false)
})
