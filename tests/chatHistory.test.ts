import assert from 'node:assert/strict'
import test from 'node:test'
import {
  appendBounded,
  upsertBoundedRecord,
} from '../src/stores/chatHistory.ts'

test('keeps only the newest chat messages after reaching the history limit', () => {
  assert.deepEqual(
    appendBounded(['first', 'second'], 'third', 2),
    ['second', 'third'],
  )
})

test('disables retained history when the configured limit is zero', () => {
  assert.deepEqual(appendBounded(['first'], 'second', 0), [])
})

test('keeps only the newest keyed conversations after reaching the limit', () => {
  const conversations = upsertBoundedRecord(
    {
      first: { id: 'first', active: false },
      second: { id: 'second', active: false },
    },
    { id: 'third', active: true },
    2,
  )

  assert.deepEqual(Object.keys(conversations), ['second', 'third'])
})

test('moves an updated conversation to the newest retained position', () => {
  const conversations = upsertBoundedRecord(
    {
      first: { id: 'first', active: false },
      second: { id: 'second', active: false },
    },
    { id: 'first', active: true },
    2,
  )

  assert.deepEqual(Object.keys(conversations), ['second', 'first'])
  assert.equal(conversations.first.active, true)
})
