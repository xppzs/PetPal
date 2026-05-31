import assert from 'node:assert/strict'
import test from 'node:test'
import { createSafeReplyPreview } from '../src/components/desktop/replyPreview.ts'

test('keeps a short natural desktop text reply preview', () => {
  assert.equal(createSafeReplyPreview('  hello there  '), 'hello there')
})

test('truncates long desktop previews while preserving the full chat message elsewhere', () => {
  assert.equal(createSafeReplyPreview('abcdefghij', 6), 'abc...')
})

test('hides reply previews that may expose sensitive desktop content', () => {
  assert.equal(createSafeReplyPreview('open https://example.com'), null)
  assert.equal(createSafeReplyPreview('file C:\\Users\\name\\secret.txt'), null)
  assert.equal(createSafeReplyPreview('first line\nsecond line'), null)
  assert.equal(createSafeReplyPreview('token=abc123'), null)
})
