export function appendBounded<T>(items: T[], item: T, limit: number): T[] {
  if (limit <= 0) return []
  return [...items, item].slice(-limit)
}

export function upsertBoundedRecord<T extends { id: string }>(
  record: Record<string, T>,
  item: T,
  limit: number,
): Record<string, T> {
  if (limit <= 0) return {}

  const retained = Object.values(record)
    .filter((existing) => existing.id !== item.id)
    .concat(item)
    .slice(-limit)

  return Object.fromEntries(retained.map((entry) => [entry.id, entry]))
}
