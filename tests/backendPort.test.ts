import assert from 'node:assert/strict'
import test from 'node:test'
import {
  buildBackendUrl,
  classifyBackendHealth,
  findBackendPort,
  parseBackendPort,
} from '../electron/backendPort.ts'

test('reuses an existing PetPal backend', async () => {
  const result = await findBackendPort(async (port) => (
    port === 8765 ? 'petpal' : 'available'
  ))

  assert.deepEqual(result, { port: 8765, reuseExisting: true })
})

test('selects the next available port when another app owns the default', async () => {
  const result = await findBackendPort(async (port) => (
    port === 8765 ? 'occupied' : 'available'
  ))

  assert.deepEqual(result, { port: 8766, reuseExisting: false })
  assert.equal(buildBackendUrl(result.port), 'ws://127.0.0.1:8766/ws')
})

test('only reuses a PetPal backend with the current protocol version', () => {
  assert.equal(classifyBackendHealth(200, {
    service: 'petpal',
    protocolVersion: 2,
  }), 'petpal')
  assert.equal(classifyBackendHealth(200, {
    service: 'petpal',
    protocolVersion: 1,
  }), 'occupied')
  assert.equal(classifyBackendHealth(200, {
    service: 'petpal',
  }), 'occupied')
})

test('uses the configured backend port only when it is a valid TCP port', () => {
  assert.equal(parseBackendPort('8766'), 8766)
  assert.equal(parseBackendPort('0'), 8765)
  assert.equal(parseBackendPort('65536'), 8765)
  assert.equal(parseBackendPort('8765.5'), 8765)
  assert.equal(parseBackendPort('not-a-port'), 8765)
})
