import assert from 'node:assert/strict'
import test from 'node:test'
import {
  getLineDogDefaultFacing,
  getLineDogAnimationAssets,
  lineDogAnimations,
  preloadLineDogAnimations,
} from '../src/components/desktop/lineDogAnimations.ts'

test('animation manifest exposes every supported line-dog action', () => {
  for (const animations of Object.values(lineDogAnimations)) {
    assert.deepEqual(Object.keys(animations), [
      'idle',
      'patrol',
      'climb',
      'speak',
      'happy',
      'sad',
      'think',
      'drag',
      'interact',
    ])
  }
})

test('animation preloading requests each shared asset only once', () => {
  const requested: { src: string }[] = []

  preloadLineDogAnimations(() => {
    const image = { src: '' }
    requested.push(image)
    return image
  })

  assert.deepEqual(
    requested.map((image) => image.src),
    getLineDogAnimationAssets(),
  )
  assert.equal(new Set(requested.map((image) => image.src)).size, requested.length)
})

test('uses each line dog sprite sheet default horizontal facing', () => {
  assert.equal(getLineDogDefaultFacing('cat_tsundere_01'), 'right')
  assert.equal(getLineDogDefaultFacing('dog_enthusiastic_01'), 'left')
  assert.equal(getLineDogDefaultFacing('dog_enthusiastic_copy'), 'left')
})
