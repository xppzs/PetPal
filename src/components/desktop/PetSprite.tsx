import React, { useCallback, useEffect, useRef, useState } from 'react'
import { PetState } from '../../types/pet'
import { LineDogAvatar, LineDogVisualState } from './LineDogAvatar'
import { createSafeSpeechPreview } from './speechPreview'
import {
  createPatrolBurst,
  createRestDuration,
  getAvatarScale,
  hasExceededDragThreshold,
} from './petBehavior'
import {
  advanceDistance,
  clampPosition,
  EdgePlacement,
  lerpPosition,
  nearestPerimeterPoint,
  perimeterLength,
  PetMotionSnapshot,
  placementAtDistance,
  Position,
} from './petMotion'
import {
  createWindowVisitDuration,
  createWindowVisitTarget,
  isWindowVisitProbeDue,
  shouldAttemptWindowVisit,
} from './windowVisit'
import { getPetExpressionOverlay } from './petExpression'
import { PetExpressionOverlay } from './PetExpressionOverlay'
import { getLineDogDefaultFacing } from './lineDogAnimations'

interface PetSpriteProps {
  pet: PetState
  position: Position
  onClick: () => void
  interactionToken: string | null
  interactionRole: 'visual' | 'hidden' | null
  onMotionUpdate: (snapshot: PetMotionSnapshot) => void
}

const RETURN_SPEED = 240
const RELEASE_PAUSE_MS = 650
const DRAG_THRESHOLD = 3
const WINDOW_VISIT_PROBE_INTERVAL_MS = 15000
const WINDOW_VISIT_SPEED = 180

function getViewport() {
  return { width: window.innerWidth, height: window.innerHeight }
}

function getFrameKey(
  state: PetState['agentState'],
  emotion: PetState['emotion'],
): LineDogVisualState {
  if (state === 'interacting_user' || state === 'interacting_pet') return 'speak'
  if (state === 'thinking') return 'think'
  if (emotion.valence > 0.5 && emotion.arousal > 0.5) return 'happy'
  if (emotion.valence < -0.3) return 'sad'
  return 'idle'
}

function getGlowColor(emotion: PetState['emotion']) {
  const { valence, arousal } = emotion
  if (valence > 0.3) return 'rgba(255, 200, 50, 0.4)'
  if (valence < -0.3) return 'rgba(100, 100, 200, 0.4)'
  if (arousal > 0.6) return 'rgba(255, 100, 50, 0.4)'
  return 'rgba(200, 200, 200, 0.3)'
}

export const PetSprite: React.FC<PetSpriteProps> = ({
  pet,
  position,
  onClick,
  interactionToken,
  interactionRole,
  onMotionUpdate,
}) => {
  const initialPlacementRef = useRef<EdgePlacement | null>(null)
  if (!initialPlacementRef.current) {
    initialPlacementRef.current = nearestPerimeterPoint(position, getViewport())
  }
  const initialPlacement = initialPlacementRef.current

  const [isDragging, setIsDragging] = useState(false)
  const [currentPos, setCurrentPos] = useState(initialPlacement.position)
  const [rotation, setRotation] = useState(initialPlacement.rotation)
  const [phase, setPhase] = useState<PetMotionSnapshot['phase']>('resting')
  const [direction, setDirection] = useState<1 | -1>(1)
  const [isBlinking, setIsBlinking] = useState(false)
  const [visibleSpeech, setVisibleSpeech] = useState<string | null>(null)

  const currentPosRef = useRef(initialPlacement.position)
  const edgePlacementRef = useRef(initialPlacement)
  const perimeterDistanceRef = useRef(initialPlacement.distance)
  const directionRef = useRef<1 | -1>(1)
  const patrolSpeedRef = useRef(0)
  const patrolUntilRef = useRef(0)
  const phaseRef = useRef<PetMotionSnapshot['phase']>('resting')
  const lastFrameRef = useRef<number | null>(null)
  const returnReadyAtRef = useRef(0)
  const returnTargetRef = useRef(initialPlacement)
  const windowVisitTargetRef = useRef<Position | null>(null)
  const windowVisitUntilRef = useRef(0)
  const nextWindowVisitProbeAtRef = useRef(0)
  const dragOffsetRef = useRef({ x: 0, y: 0 })
  const dragStartRef = useRef({ x: 0, y: 0 })
  const draggedRef = useRef(false)
  const onMotionUpdateRef = useRef(onMotionUpdate)

  useEffect(() => {
    onMotionUpdateRef.current = onMotionUpdate
  }, [onMotionUpdate])

  const publishSnapshot = useCallback((
    nextPhase = phaseRef.current,
    nextPosition = currentPosRef.current,
    placement = edgePlacementRef.current,
  ) => {
    onMotionUpdateRef.current({
      petId: pet.petId,
      phase: nextPhase,
      position: nextPosition,
      edge: placement.edge,
      rotation: placement.rotation,
      distance: placement.distance,
    })
  }, [pet.petId])

  const setMotionPhase = useCallback((nextPhase: PetMotionSnapshot['phase']) => {
    phaseRef.current = nextPhase
    setPhase(nextPhase)
    publishSnapshot(nextPhase)
  }, [publishSnapshot])

  const startPatrolling = useCallback(() => {
    const burst = createPatrolBurst()
    directionRef.current = burst.direction
    patrolSpeedRef.current = burst.speed
    patrolUntilRef.current = performance.now() + burst.durationMs
    setDirection(burst.direction)
    setMotionPhase('patrolling')
  }, [setMotionPhase])

  const applyEdgePlacement = useCallback((placement: EdgePlacement) => {
    perimeterDistanceRef.current = placement.distance
    edgePlacementRef.current = placement
    currentPosRef.current = placement.position
    setCurrentPos(placement.position)
    setRotation(placement.rotation)
    publishSnapshot(phaseRef.current, placement.position, placement)
  }, [publishSnapshot])

  useEffect(() => {
    publishSnapshot()
  }, [publishSnapshot])

  useEffect(() => {
    if (!pet.currentSpeech) {
      setVisibleSpeech(null)
      return
    }

    setVisibleSpeech(createSafeSpeechPreview(pet.currentSpeech))
    const timer = setTimeout(() => setVisibleSpeech(null), 4000)
    return () => clearTimeout(timer)
  }, [pet.currentSpeech])

  useEffect(() => {
    let blinkEndTimer: ReturnType<typeof setTimeout> | null = null
    let blinkTimer: ReturnType<typeof setTimeout> | null = null

    const scheduleBlink = () => {
      blinkTimer = setTimeout(() => {
        setIsBlinking(true)
        blinkEndTimer = setTimeout(() => setIsBlinking(false), 150)
        scheduleBlink()
      }, 2000 + Math.random() * 3000)
    }

    scheduleBlink()
    return () => {
      if (blinkTimer) clearTimeout(blinkTimer)
      if (blinkEndTimer) clearTimeout(blinkEndTimer)
    }
  }, [])

  useEffect(() => {
    if (phase !== 'resting' || interactionToken) return
    const timer = setTimeout(() => {
      startPatrolling()
    }, createRestDuration())
    return () => clearTimeout(timer)
  }, [interactionToken, phase, startPatrolling])

  useEffect(() => {
    if (phase !== 'resting' || interactionToken) return
    let visitProbeActive = true

    const tryWindowVisit = async () => {
      const now = performance.now()
      if (
        phaseRef.current !== 'resting'
        || !isWindowVisitProbeDue(now, nextWindowVisitProbeAtRef.current)
        || !shouldAttemptWindowVisit()
        || !window.electronAPI?.getActiveWindowBounds
      ) {
        return
      }
      nextWindowVisitProbeAtRef.current = now + WINDOW_VISIT_PROBE_INTERVAL_MS

      const activeWindowBounds = await window.electronAPI.getActiveWindowBounds()
      if (!visitProbeActive || phaseRef.current !== 'resting' || !activeWindowBounds) return

      const visitTarget = createWindowVisitTarget(activeWindowBounds, getViewport())
      if (!visitTarget) return

      windowVisitTargetRef.current = visitTarget
      windowVisitUntilRef.current = 0
      setMotionPhase('visiting_window')
    }

    void tryWindowVisit()
    return () => {
      visitProbeActive = false
    }
  }, [interactionToken, phase, setMotionPhase])

  useEffect(() => {
    if (isDragging) return
    if (interactionToken) {
      setMotionPhase('interacting')
    } else if (phaseRef.current === 'interacting') {
      setMotionPhase('resting')
    }
  }, [interactionToken, isDragging, setMotionPhase])

  useEffect(() => {
    if (
      phase !== 'patrolling'
      && phase !== 'returning'
      && phase !== 'visiting_window'
    ) return
    let frameId = 0

    const frame = (now: number) => {
      const lastFrame = lastFrameRef.current ?? now
      const deltaSeconds = Math.min(0.1, (now - lastFrame) / 1000)
      lastFrameRef.current = now

      if (phaseRef.current === 'patrolling') {
        if (now >= patrolUntilRef.current) {
          setMotionPhase('resting')
          return
        }
        const viewport = getViewport()
        const advance = advanceDistance(
          perimeterDistanceRef.current,
          patrolSpeedRef.current * deltaSeconds,
          directionRef.current,
          perimeterLength(viewport),
        )
        perimeterDistanceRef.current = advance.distance
        if (advance.direction !== directionRef.current) {
          directionRef.current = advance.direction
          setDirection(advance.direction)
        }
        applyEdgePlacement(placementAtDistance(perimeterDistanceRef.current, viewport))
      } else if (phaseRef.current === 'visiting_window') {
        const target = windowVisitTargetRef.current
        if (!target) {
          setMotionPhase('resting')
          return
        }

        const from = currentPosRef.current
        const remaining = Math.hypot(target.x - from.x, target.y - from.y)
        const step = WINDOW_VISIT_SPEED * deltaSeconds
        if (remaining > step) {
          const nextPosition = lerpPosition(from, target, step / remaining)
          currentPosRef.current = nextPosition
          setCurrentPos(nextPosition)
          publishSnapshot('visiting_window', nextPosition)
        } else if (windowVisitUntilRef.current === 0) {
          currentPosRef.current = target
          setCurrentPos(target)
          windowVisitUntilRef.current = now + createWindowVisitDuration()
          publishSnapshot('visiting_window', target)
        } else if (now >= windowVisitUntilRef.current) {
          returnTargetRef.current = nearestPerimeterPoint(target, getViewport())
          returnReadyAtRef.current = now
          windowVisitTargetRef.current = null
          setMotionPhase('returning')
        }
      } else if (
        phaseRef.current === 'returning'
        && now >= returnReadyAtRef.current
      ) {
        const target = returnTargetRef.current
        const from = currentPosRef.current
        const remaining = Math.hypot(
          target.position.x - from.x,
          target.position.y - from.y,
        )
        const step = RETURN_SPEED * deltaSeconds

        if (remaining <= step || remaining === 0) {
          applyEdgePlacement(target)
          setMotionPhase('resting')
        } else {
          const nextPosition = lerpPosition(from, target.position, step / remaining)
          currentPosRef.current = nextPosition
          setCurrentPos(nextPosition)
          publishSnapshot('returning', nextPosition, target)
        }
      }

      if (
        phaseRef.current === 'patrolling'
        || phaseRef.current === 'returning'
        || phaseRef.current === 'visiting_window'
      ) {
        frameId = requestAnimationFrame(frame)
      }
    }

    frameId = requestAnimationFrame(frame)
    return () => {
      cancelAnimationFrame(frameId)
      lastFrameRef.current = null
    }
  }, [applyEdgePlacement, phase, publishSnapshot, setMotionPhase])

  useEffect(() => {
    const onResize = () => {
      const viewport = getViewport()
      if (phaseRef.current === 'dragged') {
        const nextPosition = clampPosition(currentPosRef.current, viewport)
        const target = nearestPerimeterPoint(nextPosition, viewport)
        currentPosRef.current = nextPosition
        edgePlacementRef.current = target
        setCurrentPos(nextPosition)
        setRotation(0)
        publishSnapshot('dragged', nextPosition, target)
        return
      }

      if (phaseRef.current === 'returning') {
        returnTargetRef.current = nearestPerimeterPoint(currentPosRef.current, viewport)
        return
      }

      if (phaseRef.current === 'visiting_window') {
        const nextPosition = clampPosition(currentPosRef.current, viewport)
        currentPosRef.current = nextPosition
        setCurrentPos(nextPosition)
        if (windowVisitTargetRef.current) {
          windowVisitTargetRef.current = clampPosition(windowVisitTargetRef.current, viewport)
        }
        publishSnapshot('visiting_window', nextPosition)
        return
      }

      applyEdgePlacement(placementAtDistance(perimeterDistanceRef.current, viewport))
    }

    window.addEventListener('resize', onResize)
    return () => window.removeEventListener('resize', onResize)
  }, [applyEdgePlacement, publishSnapshot])

  const handleMouseDown = useCallback((event: React.MouseEvent) => {
    event.preventDefault()
    draggedRef.current = false
    dragStartRef.current = { x: event.clientX, y: event.clientY }
    dragOffsetRef.current = {
      x: event.clientX - currentPosRef.current.x,
      y: event.clientY - currentPosRef.current.y,
    }
    setIsDragging(true)
    window.electronAPI?.setIgnoreMouseEvents(false)
  }, [])

  useEffect(() => {
    if (!isDragging) return

    const onMove = (event: MouseEvent) => {
      if (hasExceededDragThreshold(
        dragStartRef.current,
        { x: event.clientX, y: event.clientY },
        DRAG_THRESHOLD,
      )) {
        if (!draggedRef.current) {
          setRotation(0)
          setMotionPhase('dragged')
        }
        draggedRef.current = true
      }
      if (!draggedRef.current) return

      const nextPosition = clampPosition({
        x: event.clientX - dragOffsetRef.current.x,
        y: event.clientY - dragOffsetRef.current.y,
      }, getViewport())
      const target = nearestPerimeterPoint(nextPosition, getViewport())

      currentPosRef.current = nextPosition
      edgePlacementRef.current = target
      setCurrentPos(nextPosition)
      setRotation(0)
      publishSnapshot('dragged', nextPosition, target)
    }

    const onUp = () => {
      setIsDragging(false)
      if (!draggedRef.current) {
        window.electronAPI?.setIgnoreMouseEvents(true)
        return
      }
      const target = nearestPerimeterPoint(currentPosRef.current, getViewport())
      edgePlacementRef.current = target
      returnTargetRef.current = target
      returnReadyAtRef.current = performance.now() + RELEASE_PAUSE_MS
      setMotionPhase('returning')
      window.electronAPI?.setIgnoreMouseEvents(true)
    }

    window.addEventListener('mousemove', onMove)
    window.addEventListener('mouseup', onUp)
    return () => {
      window.removeEventListener('mousemove', onMove)
      window.removeEventListener('mouseup', onUp)
    }
  }, [isDragging, publishSnapshot, setMotionPhase])

  let visualState: LineDogVisualState = getFrameKey(pet.agentState, pet.emotion)
  if (visibleSpeech) visualState = 'speak'
  if (isBlinking && visualState === 'idle') visualState = 'blink'

  const motionVisualState: LineDogVisualState | null =
    phase === 'dragged' ? 'drag'
      : phase === 'interacting' ? 'interact'
        : phase === 'patrolling' || phase === 'returning' ? 'patrol'
          : null
  if (motionVisualState) visualState = motionVisualState
  if (
    phase === 'patrolling'
    && edgePlacementRef.current.edge !== 'bottom'
  ) {
    visualState = 'climb'
  }

  const getAnimClass = () => {
    if (phase === 'dragged') return 'pet-dragging'
    if (phase === 'patrolling' || phase === 'returning' || phase === 'visiting_window') return 'pet-patrolling'
    if (phase === 'interacting') return 'pet-interacting'
    if (pet.agentState === 'interacting_user' || pet.agentState === 'interacting_pet') return 'pet-speaking'
    if (pet.agentState === 'thinking') return 'pet-thinking'
    if (pet.emotion.valence > 0.5 && pet.emotion.arousal > 0.5) return 'pet-happy'
    if (pet.emotion.valence < -0.3) return 'pet-sad'
    return 'pet-idle'
  }

  const interactionClass = interactionRole === 'hidden'
    ? 'pet-interaction-hidden'
    : ''
  const avatarScale = getAvatarScale(
    edgePlacementRef.current.edge,
    direction,
    getLineDogDefaultFacing(pet.petId),
  )
  const isClimbing = phase === 'patrolling' && edgePlacementRef.current.edge !== 'bottom'
  const expressionOverlay = getPetExpressionOverlay(pet.emotion.primaryEmotion, phase)

  return (
    <div
      className={`pet-sprite ${getAnimClass()} ${isClimbing ? 'pet-climbing' : ''} ${interactionClass}`}
      style={{ left: currentPos.x, top: currentPos.y }}
      onMouseDown={handleMouseDown}
      onClick={(event) => {
        if (!draggedRef.current) {
          event.stopPropagation()
          onClick()
        }
      }}
      onMouseEnter={() => window.electronAPI?.setIgnoreMouseEvents(false)}
      onMouseLeave={() => {
        if (!isDragging) window.electronAPI?.setIgnoreMouseEvents(true)
      }}
    >
      <div
        className="pet-avatar-orientation"
        style={{ transform: `rotate(${rotation}deg)` }}
      >
        <div
          className="pet-avatar-facing"
          style={{ transform: `scale(${avatarScale.x}, ${avatarScale.y})` }}
        >
          <div
            className="pet-avatar"
            style={{ filter: `drop-shadow(0 0 10px ${getGlowColor(pet.emotion)})` }}
          >
            <LineDogAvatar petId={pet.petId} visualState={visualState} />
          </div>
        </div>
      </div>

      <PetExpressionOverlay overlay={expressionOverlay} />

      {visibleSpeech && (
        <div className="speech-bubble">
          <div className="speech-text">{visibleSpeech}</div>
          <div className="speech-tail" />
        </div>
      )}
    </div>
  )
}
