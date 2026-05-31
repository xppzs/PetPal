export type LineDogPetName = 'tuanzai' | 'maimai'
export type LineDogDefaultFacing = 'left' | 'right'
export type LineDogAnimationState =
  | 'idle'
  | 'patrol'
  | 'climb'
  | 'speak'
  | 'happy'
  | 'sad'
  | 'think'
  | 'drag'
  | 'interact'

interface PreloadImage {
  src: string
}

export function getLineDogPetName(petId: string): LineDogPetName {
  return petId.startsWith('dog_enthusiastic_') ? 'maimai' : 'tuanzai'
}

export function getLineDogDefaultFacing(petId: string): LineDogDefaultFacing {
  return getLineDogPetName(petId) === 'maimai' ? 'left' : 'right'
}

export const lineDogAnimations: Record<
  LineDogPetName,
  Record<LineDogAnimationState, string>
> = {
  tuanzai: {
    idle: '/line-dogs/tuanzai/idle.gif',
    patrol: '/line-dogs/tuanzai/happy.gif',
    climb: '/line-dogs/tuanzai/happy.gif',
    speak: '/line-dogs/tuanzai/speak.gif',
    happy: '/line-dogs/tuanzai/happy.gif',
    sad: '/line-dogs/tuanzai/sad.gif',
    think: '/line-dogs/tuanzai/think.gif',
    drag: '/line-dogs/shared/drag.gif',
    interact: '/line-dogs/shared/interact.gif',
  },
  maimai: {
    idle: '/line-dogs/maimai/idle.gif',
    patrol: '/line-dogs/maimai/idle.gif',
    climb: '/line-dogs/maimai/happy.gif',
    speak: '/line-dogs/maimai/speak.gif',
    happy: '/line-dogs/maimai/happy.gif',
    sad: '/line-dogs/maimai/sad.gif',
    think: '/line-dogs/maimai/think.gif',
    drag: '/line-dogs/shared/drag.gif',
    interact: '/line-dogs/shared/interact.gif',
  },
}

export function getLineDogAnimationAssets() {
  return [...new Set(
    Object.values(lineDogAnimations).flatMap((animations) => (
      Object.values(animations)
    )),
  )]
}

export function preloadLineDogAnimations(
  createImage: () => PreloadImage = () => new Image(),
) {
  for (const src of getLineDogAnimationAssets()) {
    const image = createImage()
    image.src = src
  }
}
