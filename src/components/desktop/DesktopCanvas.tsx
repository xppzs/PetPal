import React, { useCallback, useEffect, useRef, useState } from 'react'
import { PetState } from '../../types/pet'
import { canPetsInteract } from './petInteraction'
import { PetMotionSnapshot } from './petMotion'
import { PetSprite } from './PetSprite'

interface DesktopCanvasProps {
  pets: PetState[]
  onPetClick: (petId: string) => void
}

const INTERACTION_MS = 3200
const INTERACTION_COOLDOWN_MS = 9000

export const DesktopCanvas: React.FC<DesktopCanvasProps> = ({
  pets,
  onPetClick,
}) => {
  const snapshotsRef = useRef<Record<string, PetMotionSnapshot>>({})
  const interactionTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const interactionTokenRef = useRef<string | null>(null)
  const cooldownUntilRef = useRef(0)
  const [interactionToken, setInteractionToken] = useState<string | null>(null)

  const clearInteraction = useCallback(() => {
    if (interactionTimeoutRef.current) {
      clearTimeout(interactionTimeoutRef.current)
      interactionTimeoutRef.current = null
    }
    interactionTokenRef.current = null
    setInteractionToken(null)
  }, [])

  useEffect(() => () => {
    if (interactionTimeoutRef.current) {
      clearTimeout(interactionTimeoutRef.current)
    }
  }, [])

  const handleMotionUpdate = useCallback((snapshot: PetMotionSnapshot) => {
    snapshotsRef.current[snapshot.petId] = snapshot

    if (snapshot.phase === 'dragged') {
      if (interactionTokenRef.current) clearInteraction()
      return
    }
    if (interactionTokenRef.current || pets.length !== 2) return

    const [left, right] = pets.map((pet) => snapshotsRef.current[pet.petId])
    if (
      !left
      || !right
      || !canPetsInteract(left, right, Date.now(), cooldownUntilRef.current)
    ) {
      return
    }

    const nextInteractionToken = crypto.randomUUID()
    interactionTokenRef.current = nextInteractionToken
    setInteractionToken(nextInteractionToken)
    cooldownUntilRef.current = Date.now() + INTERACTION_COOLDOWN_MS
    interactionTimeoutRef.current = setTimeout(clearInteraction, INTERACTION_MS)
  }, [clearInteraction, pets])

  const getPosition = (index: number, total: number) => {
    const petWidth = 140
    const spacing = 60
    const totalWidth = total * petWidth + (total - 1) * spacing
    const startX = (window.innerWidth - totalWidth) / 2
    return {
      x: startX + index * (petWidth + spacing),
      y: window.innerHeight - 200,
    }
  }

  return (
    <div className="desktop-canvas">
      {pets.map((pet, index) => {
        const defaultPos = getPosition(index, pets.length)
        const pos = pet.position.x !== 0 ? pet.position : defaultPos
        const interactionRole = interactionToken
          ? index === 0 ? 'visual' : 'hidden'
          : null

        return (
          <PetSprite
            key={pet.petId}
            pet={pet}
            position={pos}
            interactionToken={interactionToken}
            interactionRole={interactionRole}
            onMotionUpdate={handleMotionUpdate}
            onClick={() => onPetClick(pet.petId)}
          />
        )
      })}

      <style>{`
        .desktop-canvas {
          width: 100%;
          height: 100%;
          position: relative;
          pointer-events: none;
        }
      `}</style>
    </div>
  )
}
