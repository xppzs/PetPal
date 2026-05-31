import { screen } from 'electron'

/**
 * Get the primary display work area dimensions
 */
export function getWorkArea() {
  return screen.getPrimaryDisplay().workAreaSize
}

/**
 * Clamp a position to keep the window within the visible screen area
 */
export function clampToScreen(
  x: number,
  y: number,
  windowWidth: number,
  windowHeight: number
): { x: number; y: number } {
  const { width, height } = getWorkArea()
  return {
    x: Math.max(0, Math.min(x, width - windowWidth)),
    y: Math.max(0, Math.min(y, height - windowHeight)),
  }
}

/**
 * Get default position for a pet (bottom of screen)
 */
export function getDefaultPetPosition(index: number, totalPets: number) {
  const { width, height } = getWorkArea()
  const petWidth = 120
  const spacing = 40
  const totalWidth = totalPets * petWidth + (totalPets - 1) * spacing
  const startX = (width - totalWidth) / 2

  return {
    x: startX + index * (petWidth + spacing),
    y: height - 160,
  }
}
