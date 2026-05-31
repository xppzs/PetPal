import assert from 'node:assert/strict'
import test from 'node:test'
import { isServerMessage } from '../src/hooks/wsProtocolValidation.ts'

test('accepts a complete pet text reply message', () => {
  assert.equal(isServerMessage({
    type: 'pet_reply',
    petId: 'dog_enthusiastic_01',
    text: 'hello',
    emotion: 'happy',
  }), true)
})

test('rejects server messages that omit required fields', () => {
  assert.equal(isServerMessage({
    type: 'pet_reply',
    petId: 'dog_enthusiastic_01',
  }), false)
})

test('rejects the retired pet_speak message type', () => {
  assert.equal(isServerMessage({
    type: 'pet_speak',
    petId: 'dog_enthusiastic_01',
    text: 'hello',
    emotion: 'happy',
  }), false)
})

test('rejects unknown server message types', () => {
  assert.equal(isServerMessage({
    type: 'execute_arbitrary_command',
  }), false)
})
