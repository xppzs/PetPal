import assert from 'node:assert/strict'
import test from 'node:test'
import { createSafeSpeechPreview } from '../src/components/desktop/speechPreview.ts'

test('keeps a short natural desktop speech preview', () => {
  assert.equal(createSafeSpeechPreview('  今天也辛苦啦  '), '今天也辛苦啦')
})

test('truncates long desktop previews while preserving the full chat message elsewhere', () => {
  assert.equal(createSafeSpeechPreview('一二三四五六七八九十', 6), '一二三四五…')
})

test('hides speech previews that may expose sensitive desktop content', () => {
  assert.equal(createSafeSpeechPreview('打开 https://example.com 看看'), null)
  assert.equal(createSafeSpeechPreview('文件在 C:\\Users\\name\\secret.txt'), null)
  assert.equal(createSafeSpeechPreview('第一行\n第二行'), null)
  assert.equal(createSafeSpeechPreview('token=abc123'), null)
})
