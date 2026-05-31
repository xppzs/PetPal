import assert from 'node:assert/strict'
import test from 'node:test'
import {
  PET_DIALOGUE_REQUEST_COOLDOWN_MS,
  shouldRequestPetDialogue,
} from '../src/components/desktop/petDialogue.ts'

test('allows a meeting dialogue request outside cooldown', () => {
  assert.equal(shouldRequestPetDialogue(1000, 0), true)
})

test('blocks repeated meeting dialogue requests during cooldown', () => {
  assert.equal(shouldRequestPetDialogue(1000, 1001), false)
})

test('allows a meeting dialogue request at the cooldown boundary', () => {
  assert.equal(shouldRequestPetDialogue(
    PET_DIALOGUE_REQUEST_COOLDOWN_MS,
    PET_DIALOGUE_REQUEST_COOLDOWN_MS,
  ), true)
})
