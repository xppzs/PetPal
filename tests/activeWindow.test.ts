import assert from 'node:assert/strict'
import test from 'node:test'
import { sanitizeActiveWindowBounds } from '../electron/activeWindow.ts'

const validSample = {
  pid: 4321,
  visible: true,
  minimized: false,
  left: 10,
  top: 20,
  right: 1010,
  bottom: 720,
}

test('returns rectangle-only bounds for a visible external Windows window', () => {
  assert.deepEqual(
    sanitizeActiveWindowBounds(validSample, 1234, 'win32'),
    { x: 10, y: 20, width: 1000, height: 700 },
  )
})

test('rejects PetPal-owned, hidden, minimized, and tiny windows', () => {
  assert.equal(sanitizeActiveWindowBounds(validSample, 4321, 'win32'), null)
  assert.equal(sanitizeActiveWindowBounds({ ...validSample, visible: false }, 1234, 'win32'), null)
  assert.equal(sanitizeActiveWindowBounds({ ...validSample, minimized: true }, 1234, 'win32'), null)
  assert.equal(sanitizeActiveWindowBounds({ ...validSample, right: 80 }, 1234, 'win32'), null)
})

test('returns null on unsupported platforms and malformed samples', () => {
  assert.equal(sanitizeActiveWindowBounds(validSample, 1234, 'darwin'), null)
  assert.equal(sanitizeActiveWindowBounds({ ...validSample, left: Number.NaN }, 1234, 'win32'), null)
  assert.equal(sanitizeActiveWindowBounds(null, 1234, 'win32'), null)
})
