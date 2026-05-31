import {
  getLineDogPetName,
  lineDogAnimations,
  LineDogAnimationState,
} from './lineDogAnimations'

export type LineDogVisualState =
  | 'idle'
  | 'patrol'
  | 'climb'
  | 'speak'
  | 'happy'
  | 'sad'
  | 'think'
  | 'blink'
  | 'drag'
  | 'interact'

interface LineDogAvatarProps {
  petId: string
  visualState: LineDogVisualState
}

export function LineDogAvatar({ petId, visualState }: LineDogAvatarProps) {
  const pet = getLineDogPetName(petId)
  const animationState: LineDogAnimationState = visualState === 'blink'
    ? 'idle'
    : visualState
  const petName = pet === 'maimai' ? '\u9ea6\u9ea6' : '\u56e2\u5b50'

  return (
    <img
      alt={`${petName}, ${visualState}`}
      className="line-dog-avatar"
      draggable={false}
      src={lineDogAnimations[pet][animationState]}
    />
  )
}
