import assert from 'node:assert/strict'
import test from 'node:test'
import {
  createPatrolBurst,
  createRestDuration,
  getAvatarScale,
  hasExceededDragThreshold,
} from '../src/components/desktop/petBehavior.ts'

test('creates independent patrol bursts within the configured ranges', () => {
  const values = [0, 0.25, 0.5, 0.75, 1, 1]
  let index = 0
  const random = () => values[index++]

  const first = createPatrolBurst(random)
  const second = createPatrolBurst(random)

  assert.deepEqual(first, {
    direction: -1,
    speed: 40,
    durationMs: 6000,
  })
  assert.deepEqual(second, {
    direction: 1,
    speed: 70,
    durationMs: 9000,
  })
})

test('creates resting pauses between two and eight seconds', () => {
  assert.equal(createRestDuration(() => 0), 2000)
  assert.equal(createRestDuration(() => 1), 8000)
})

test('mirrors a bottom-edge avatar only while moving left', () => {
  assert.deepEqual(getAvatarScale('bottom', 1), { x: 1, y: 1 })
  assert.deepEqual(getAvatarScale('bottom', -1), { x: -1, y: 1 })
})

test('mirrors a left-facing bottom-edge avatar only while moving right', () => {
  assert.deepEqual(getAvatarScale('bottom', 1, 'left'), { x: -1, y: 1 })
  assert.deepEqual(getAvatarScale('bottom', -1, 'left'), { x: 1, y: 1 })
})

test('mirrors a climbing avatar vertically only while descending', () => {
  assert.deepEqual(getAvatarScale('left', -1), { x: 1, y: 1 })
  assert.deepEqual(getAvatarScale('left', 1), { x: 1, y: -1 })
  assert.deepEqual(getAvatarScale('right', 1), { x: -1, y: 1 })
  assert.deepEqual(getAvatarScale('right', -1), { x: -1, y: -1 })
})

test('keeps a left-facing climbing avatar aligned to its screen edge', () => {
  assert.deepEqual(getAvatarScale('left', -1, 'left'), { x: -1, y: 1 })
  assert.deepEqual(getAvatarScale('left', 1, 'left'), { x: -1, y: -1 })
  assert.deepEqual(getAvatarScale('right', 1, 'left'), { x: 1, y: 1 })
  assert.deepEqual(getAvatarScale('right', -1, 'left'), { x: 1, y: -1 })
})

test('starts a drag only after the pointer crosses the movement threshold', () => {
  assert.equal(
    hasExceededDragThreshold({ x: 10, y: 10 }, { x: 12, y: 12 }, 3),
    false,
  )
  assert.equal(
    hasExceededDragThreshold({ x: 10, y: 10 }, { x: 14, y: 10 }, 3),
    true,
  )
})
