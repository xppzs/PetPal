import assert from 'node:assert/strict'
import test from 'node:test'
import {
  calculateReconnectDelay,
  enqueueBounded,
  flushQueuedMessages,
} from '../src/hooks/webSocketQueue.ts'

test('keeps offline websocket messages in send order', () => {
  const queued = enqueueBounded(['first'], 'second', 3)

  assert.deepEqual(queued, ['first', 'second'])
})

test('drops the oldest websocket message when the offline queue is full', () => {
  const queued = enqueueBounded(['first', 'second'], 'third', 2)

  assert.deepEqual(queued, ['second', 'third'])
})

test('keeps only the newest websocket message when capacity is one', () => {
  assert.deepEqual(enqueueBounded(['first'], 'second', 1), ['second'])
})

test('disables websocket queuing when the configured capacity is zero', () => {
  assert.deepEqual(enqueueBounded(['first'], 'second', 0), [])
})

test('keeps the unsent suffix when reconnect queue flushing fails', () => {
  const sent: string[] = []
  const remaining = flushQueuedMessages(['first', 'second', 'third'], (message) => {
    if (message === 'second') throw new Error('socket closed')
    sent.push(message)
  })

  assert.deepEqual(sent, ['first'])
  assert.deepEqual(remaining, ['second', 'third'])
})

test('backs off reconnect attempts up to a bounded maximum delay', () => {
  assert.equal(calculateReconnectDelay(0, 3000), 3000)
  assert.equal(calculateReconnectDelay(1, 3000), 6000)
  assert.equal(calculateReconnectDelay(8, 3000), 30000)
})
