export const PET_DIALOGUE_REQUEST_COOLDOWN_MS = 60000

export function shouldRequestPetDialogue(now: number, cooldownUntil: number) {
  return now >= cooldownUntil
}
