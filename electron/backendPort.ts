export type BackendPortState = 'available' | 'occupied' | 'petpal'
export type BackendPortProbe = (port: number) => Promise<BackendPortState>

export const BACKEND_PROTOCOL_VERSION = 2

export interface BackendPortSelection {
  port: number
  reuseExisting: boolean
}

export function parseBackendPort(value: string | undefined, fallback = 8765) {
  const port = Number(value)
  return Number.isInteger(port) && port >= 1 && port <= 65535
    ? port
    : fallback
}

export function classifyBackendHealth(
  statusCode: number | undefined,
  health: unknown,
): BackendPortState {
  if (typeof health !== 'object' || health === null) return 'occupied'
  const payload = health as Record<string, unknown>

  return statusCode === 200
    && payload.service === 'petpal'
    && payload.protocolVersion === BACKEND_PROTOCOL_VERSION
    ? 'petpal'
    : 'occupied'
}

export async function findBackendPort(
  probe: BackendPortProbe,
  startPort = 8765,
  attempts = 100,
): Promise<BackendPortSelection> {
  for (let offset = 0; offset < attempts; offset += 1) {
    const port = startPort + offset
    const state = await probe(port)
    if (state === 'petpal') return { port, reuseExisting: true }
    if (state === 'available') return { port, reuseExisting: false }
  }

  throw new Error(`No available PetPal backend port found after ${attempts} attempts`)
}

export function buildBackendUrl(port: number) {
  return `ws://127.0.0.1:${port}/ws`
}
