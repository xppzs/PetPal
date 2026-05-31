export const DEFAULT_PENDING_MESSAGE_LIMIT = 20
export const DEFAULT_MAX_RECONNECT_DELAY = 30000

export function enqueueBounded<T>(
  queue: T[],
  message: T,
  limit = DEFAULT_PENDING_MESSAGE_LIMIT,
): T[] {
  if (limit <= 0) return []
  return [...queue, message].slice(-limit)
}

export function flushQueuedMessages<T>(
  queue: T[],
  send: (message: T) => void,
): T[] {
  for (let index = 0; index < queue.length; index += 1) {
    try {
      send(queue[index])
    } catch {
      return queue.slice(index)
    }
  }

  return []
}

export function calculateReconnectDelay(
  attempt: number,
  baseDelay: number,
  maxDelay = DEFAULT_MAX_RECONNECT_DELAY,
) {
  return Math.min(maxDelay, Math.max(0, baseDelay) * 2 ** Math.max(0, attempt))
}
