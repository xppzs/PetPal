import {
  lineDogAnimations,
  LineDogAnimationState,
  LineDogPetName,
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
  const isMaimai = petId.startsWith('dog_enthusiastic_')
  const pet: LineDogPetName = isMaimai ? 'maimai' : 'tuanzai'
  const animationState: LineDogAnimationState = visualState === 'blink'
    ? 'idle'
    : visualState
  const petName = isMaimai ? '\u9ea6\u9ea6' : '\u56e2\u5b50'

  return (
    <img
      alt={`${petName}, ${visualState}`}
      className="line-dog-avatar"
      draggable={false}
      src={lineDogAnimations[pet][animationState]}
    />
  )
}
