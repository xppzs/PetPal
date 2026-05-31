import assert from 'node:assert/strict'
import test from 'node:test'
import { getPetExpressionOverlay } from '../src/components/desktop/petExpression.ts'

test('maps supported primary emotions to ambient expression overlays', () => {
  assert.equal(getPetExpressionOverlay('excited', 'resting'), 'excited')
  assert.equal(getPetExpressionOverlay('sleepy', 'resting'), 'sleepy')
  assert.equal(getPetExpressionOverlay('anxious', 'resting'), 'anxious')
  assert.equal(getPetExpressionOverlay('angry', 'resting'), 'angry')
  assert.equal(getPetExpressionOverlay('bored', 'resting'), 'bored')
})

test('omits ambient overlays for unsupported emotions', () => {
  assert.equal(getPetExpressionOverlay('', 'resting'), null)
  assert.equal(getPetExpressionOverlay('neutral', 'resting'), null)
  assert.equal(getPetExpressionOverlay('future-emotion', 'resting'), null)
})

test('hides ambient overlays during direct manipulation and pet interactions', () => {
  assert.equal(getPetExpressionOverlay('excited', 'dragged'), null)
  assert.equal(getPetExpressionOverlay('sleepy', 'interacting'), null)
})
