import type { PetExpressionOverlay as Overlay } from './petExpression'

interface PetExpressionOverlayProps {
  overlay: Overlay | null
}

function renderOverlaySymbol(overlay: Overlay) {
  switch (overlay) {
    case 'excited':
      return (
        <svg viewBox="0 0 48 40">
          <path d="M15 2l3.2 8.8L27 14l-8.8 3.2L15 26l-3.2-8.8L3 14l8.8-3.2z" />
          <path d="M36 17l2 5.5 5.5 2-5.5 2-2 5.5-2-5.5-5.5-2 5.5-2z" />
        </svg>
      )
    case 'sleepy':
      return <span>Zzz</span>
    case 'anxious':
      return (
        <svg viewBox="0 0 30 40">
          <path d="M15 2C12 10 5 18 5 25a10 10 0 0020 0C25 18 18 10 15 2z" />
        </svg>
      )
    case 'angry':
      return (
        <svg viewBox="0 0 42 42">
          <path d="M18 17L8 7m16 10L34 7M18 25L8 35m16-10l10 10" />
        </svg>
      )
    case 'bored':
      return <span>...</span>
  }
}

export function PetExpressionOverlay({ overlay }: PetExpressionOverlayProps) {
  if (!overlay) return null

  return (
    <span
      aria-hidden="true"
      className={`pet-expression-overlay pet-expression-${overlay}`}
    >
      {renderOverlaySymbol(overlay)}
    </span>
  )
}
