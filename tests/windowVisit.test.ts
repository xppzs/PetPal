import assert from 'node:assert/strict'
import test from 'node:test'
import {
  createWindowVisitDuration,
  createWindowVisitTarget,
  isWindowVisitProbeDue,
  shouldAttemptWindowVisit,
} from '../src/components/desktop/windowVisit.ts'

test('creates a visit target near the active window bottom edge', () => {
  assert.deepEqual(
    createWindowVisitTarget(
      { x: 100, y: 80, width: 800, height: 500 },
      { width: 1200, height: 900 },
    ),
    { x: 430, y: 588 },
  )
})

test('clamps visit targets inside the visible viewport', () => {
  assert.deepEqual(
    createWindowVisitTarget(
      { x: 1100, y: 700, width: 500, height: 500 },
      { width: 1200, height: 900 },
    ),
    { x: 1052, y: 752 },
  )
})

test('rejects tiny active windows', () => {
  assert.equal(
    createWindowVisitTarget(
      { x: 0, y: 0, width: 80, height: 80 },
      { width: 1200, height: 900 },
    ),
    null,
  )
})

test('uses a subtle visit probability and a two-to-five second pause', () => {
  assert.equal(shouldAttemptWindowVisit(() => 0.24), true)
  assert.equal(shouldAttemptWindowVisit(() => 0.25), false)
  assert.equal(createWindowVisitDuration(() => 0), 2000)
  assert.equal(createWindowVisitDuration(() => 1), 5000)
})

test('allows an immediate probe and enforces the next probe cooldown', () => {
  assert.equal(isWindowVisitProbeDue(1000, 0), true)
  assert.equal(isWindowVisitProbeDue(14999, 15000), false)
  assert.equal(isWindowVisitProbeDue(15000, 15000), true)
})
