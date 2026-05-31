const DEFAULT_PREVIEW_LENGTH = 72

const SENSITIVE_PATTERNS = [
  /https?:\/\//i,
  /\b[a-z]:\\/i,
  /(?:^|\s)\/(?:Users|home|etc|var|tmp)\//i,
  /```/,
  /\b(?:api[_-]?key|token|secret|password)\s*[:=]\s*\S+/i,
  /\bsk-[a-z0-9_-]+/i,
]

export function createSafeReplyPreview(
  text: string,
  maxLength = DEFAULT_PREVIEW_LENGTH,
): string | null {
  if (/[\r\n]/.test(text)) return null

  const normalized = text.trim().replace(/\s+/g, ' ')
  if (!normalized || maxLength <= 0) return null
  if (SENSITIVE_PATTERNS.some((pattern) => pattern.test(normalized))) return null
  if (normalized.length <= maxLength) return normalized
  if (maxLength <= 3) return '.'.repeat(maxLength)

  return `${normalized.slice(0, maxLength - 3).trimEnd()}...`
}
