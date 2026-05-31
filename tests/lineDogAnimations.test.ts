import assert from 'node:assert/strict'
import test from 'node:test'
import {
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
