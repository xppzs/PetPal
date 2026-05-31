# Line Dog Pet Avatars Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the shared pixel pet with distinct inline-SVG line dogs named 团子 and 麦麦 while preserving the current interaction and emotion behavior.

**Architecture:** Keep `PetSprite` as the desktop interaction container and move dog illustration concerns into a focused `LineDogAvatar` component. Use stable pet IDs to select the illustration, pass the existing visual state into the SVG, and update the backend character JSON without changing IDs or personality fields.

**Tech Stack:** React 19, TypeScript, inline SVG, CSS animations, Python `unittest`, Vite.

---

## File Map

- Create: `src/components/desktop/LineDogAvatar.tsx`
  - Draws the two line-dog illustrations and their local face state variants.
- Modify: `src/components/desktop/PetSprite.tsx`
  - Removes pixel-grid rendering and delegates avatar drawing to `LineDogAvatar`.
- Create: `tests/test_pet_characters.py`
  - Locks the renamed character data and stable IDs.
- Modify: `backend/data/pets/cat_tsundere.json`
  - Renames the tsundere character to 团子 and changes its appearance to a white fluffy dog.
- Modify: `backend/data/pets/dog_enthusiastic.json`
  - Renames the enthusiastic character to 麦麦 and changes its collar to red.

The repository directory currently has no `.git` metadata. Do not run commit commands during execution. Treat the end of each task as a local verification checkpoint.

### Task 1: Lock And Update Character Data

**Files:**
- Create: `tests/test_pet_characters.py`
- Modify: `backend/data/pets/cat_tsundere.json`
- Modify: `backend/data/pets/dog_enthusiastic.json`

- [ ] **Step 1: Write the failing character regression test**

Create `tests/test_pet_characters.py`:

```python
import json
import unittest
from pathlib import Path


PETS_DIR = Path(__file__).resolve().parents[1] / "backend" / "data" / "pets"


def load_pet(filename: str) -> dict:
    return json.loads((PETS_DIR / filename).read_text(encoding="utf-8"))


class PetCharacterDataTest(unittest.TestCase):
    def test_dango_is_white_fluffy_dog_with_stable_id(self) -> None:
        pet = load_pet("cat_tsundere.json")

        self.assertEqual(pet["pet_id"], "cat_tsundere_01")
        self.assertEqual(pet["name"], "团子")
        self.assertEqual(pet["animal_type"], "dog")
        self.assertEqual(pet["personality_archetype"], "tsundere")
        self.assertEqual(pet["appearance"]["primary_color"], "#FFFDF7")
        self.assertEqual(pet["appearance"]["secondary_color"], "#F2EDE3")
        self.assertEqual(pet["appearance"]["accessories"], [])
        self.assertEqual(pet["appearance"]["emoji"], "🐶")

    def test_maimai_is_tan_drop_ear_dog_with_stable_id(self) -> None:
        pet = load_pet("dog_enthusiastic.json")

        self.assertEqual(pet["pet_id"], "dog_enthusiastic_01")
        self.assertEqual(pet["name"], "麦麦")
        self.assertEqual(pet["animal_type"], "dog")
        self.assertEqual(pet["personality_archetype"], "enthusiastic")
        self.assertEqual(pet["appearance"]["primary_color"], "#E7D2AA")
        self.assertEqual(pet["appearance"]["secondary_color"], "#F47F78")
        self.assertEqual(pet["appearance"]["accessories"], ["red_collar"])
        self.assertEqual(pet["appearance"]["emoji"], "🐶")


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run the test to verify it fails**

Run:

```powershell
python -m unittest tests/test_pet_characters.py -v
```

Expected: FAIL because the files still contain `雪球`, `旺财`, and the old appearance fields.

- [ ] **Step 3: Update the two character JSON files**

In `backend/data/pets/cat_tsundere.json`, change only the top-level name, animal type, and appearance object:

```json
{
  "pet_id": "cat_tsundere_01",
  "name": "团子",
  "animal_type": "dog",
  "personality_archetype": "tsundere",
  "appearance": {
    "primary_color": "#FFFDF7",
    "secondary_color": "#F2EDE3",
    "accessories": [],
    "size": "medium",
    "emoji": "🐶"
  }
}
```

Preserve the existing `personality`, `voice`, and `initial_emotion` objects below the shown section byte-for-byte.

In `backend/data/pets/dog_enthusiastic.json`, change only the top-level name and appearance object:

```json
{
  "pet_id": "dog_enthusiastic_01",
  "name": "麦麦",
  "animal_type": "dog",
  "personality_archetype": "enthusiastic",
  "appearance": {
    "primary_color": "#E7D2AA",
    "secondary_color": "#F47F78",
    "accessories": ["red_collar"],
    "size": "medium",
    "emoji": "🐶"
  }
}
```

Preserve the existing `personality`, `voice`, and `initial_emotion` objects below the shown section byte-for-byte.

- [ ] **Step 4: Run the test to verify it passes**

Run:

```powershell
python -m unittest tests/test_pet_characters.py -v
```

Expected: 2 tests pass.

- [ ] **Step 5: Checkpoint**

Confirm that only `tests/test_pet_characters.py` and the two character JSON files changed. Skip commit because `.git` is absent.

### Task 2: Add The Inline SVG Line-Dog Component

**Files:**
- Create: `src/components/desktop/LineDogAvatar.tsx`

- [ ] **Step 1: Create the focused SVG component**

Create `src/components/desktop/LineDogAvatar.tsx`:

```tsx
import React from 'react'

export type LineDogVisualState = 'idle' | 'speak' | 'happy' | 'sad' | 'think' | 'blink'

interface LineDogAvatarProps {
  petId: string
  visualState: LineDogVisualState
}

interface FaceProps {
  visualState: LineDogVisualState
}

const lineProps = {
  fill: 'none',
  stroke: '#171512',
  strokeWidth: 5.5,
  strokeLinecap: 'round' as const,
  strokeLinejoin: 'round' as const,
}

const Face: React.FC<FaceProps> = ({ visualState }) => {
  const hasClosedEyes = visualState === 'blink' || visualState === 'happy'
  const isSad = visualState === 'sad'
  const isSpeaking = visualState === 'speak'

  return (
    <g>
      {hasClosedEyes ? (
        <>
          <path d="M51 59 q5 5 10 0" {...lineProps} />
          <path d="M79 59 q5 5 10 0" {...lineProps} />
        </>
      ) : (
        <>
          <circle cx="56" cy="60" r="3.8" fill="#171512" />
          <circle cx="84" cy="60" r="3.8" fill="#171512" />
        </>
      )}
      <ellipse cx="70" cy="70" rx="4.8" ry="4" fill="#171512" />
      {isSpeaking ? (
        <path d="M70 74 q-1 14 12 10 q7 -4 1 -11" fill="#F47F78" {...lineProps} />
      ) : isSad ? (
        <path d="M59 82 q11 -9 22 0" {...lineProps} />
      ) : (
        <path d="M70 73 q0 10 -10 10 M70 73 q1 10 11 10" {...lineProps} />
      )}
    </g>
  )
}

const DangoDog: React.FC<FaceProps> = ({ visualState }) => (
  <g>
    <path
      d="M35 38 C22 27 15 42 23 53 C9 63 17 76 25 77 C16 89 26 99 35 96 C34 112 47 119 57 112 C65 124 80 119 82 111 C94 118 106 109 101 98 C115 94 116 79 105 74 C114 62 103 52 98 52 C104 39 91 31 82 37 C77 24 61 27 57 35 C48 26 38 29 35 38 Z"
      fill="#FFFDF7"
      {...lineProps}
    />
    <path d="M32 94 C23 100 17 105 14 111 C23 114 33 114 40 109" {...lineProps} />
    <Face visualState={visualState} />
  </g>
)

const MaimaiDog: React.FC<FaceProps> = ({ visualState }) => (
  <g>
    <path
      d="M43 38 C39 24 54 19 64 30 C78 24 94 31 100 43 C112 51 111 71 101 80 C101 95 94 109 82 113 L47 113 C34 105 31 88 35 75 C24 63 28 45 43 38 Z"
      fill="#E7D2AA"
      {...lineProps}
    />
    <path d="M94 42 C113 42 120 56 112 72 C108 79 101 81 96 77" fill="#D8BB88" {...lineProps} />
    <path d="M44 40 C29 35 22 46 29 60 C32 67 36 70 39 70" fill="#D8BB88" {...lineProps} />
    <path d="M37 82 C51 91 84 93 99 82" stroke="#F47F78" strokeWidth="6" fill="none" strokeLinecap="round" />
    <path d="M82 112 C97 116 111 111 121 104" {...lineProps} />
    <Face visualState={visualState} />
  </g>
)

export const LineDogAvatar: React.FC<LineDogAvatarProps> = ({ petId, visualState }) => (
  <svg
    aria-label={petId === 'dog_enthusiastic_01' ? '麦麦线条小狗' : '团子线条小狗'}
    className="line-dog-avatar"
    role="img"
    viewBox="0 0 140 140"
  >
    {petId === 'dog_enthusiastic_01' ? (
      <MaimaiDog visualState={visualState} />
    ) : (
      <DangoDog visualState={visualState} />
    )}
  </svg>
)
```

- [ ] **Step 2: Run TypeScript to verify the standalone component compiles**

Run:

```powershell
npx tsc --noEmit
```

Expected: PASS with no TypeScript errors.

- [ ] **Step 3: Checkpoint**

Confirm that the new file contains one public component, one public visual-state type, and no image asset dependency. Skip commit because `.git` is absent.

### Task 3: Replace Pixel Rendering In PetSprite

**Files:**
- Modify: `src/components/desktop/PetSprite.tsx`

- [ ] **Step 1: Import the line-dog component**

Add this import below the `PetState` import:

```tsx
import { LineDogAvatar, LineDogVisualState } from './LineDogAvatar'
```

- [ ] **Step 2: Remove the obsolete pixel implementation**

Delete the pixel color map, grid constants, `parseFrame`, all `FRAME_*` declarations, and `FRAMES`. Keep `getFrameKey`, but type its return value:

```tsx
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
```

- [ ] **Step 3: Pass the final visual state into the new avatar**

Replace the pixel frame selection block with:

```tsx
  const baseKey = getFrameKey(pet.agentState, pet.emotion)
  let visualState: LineDogVisualState = baseKey

  if (isBlinking && baseKey === 'idle') {
    visualState = 'blink'
  }

  if (baseKey === 'speak' && animTick % 2 === 0) {
    visualState = 'idle'
  }

  const glowColor = getGlowColor(pet.emotion)
```

- [ ] **Step 4: Replace the pixel SVG render block**

Replace the current `.pet-avatar` content with:

```tsx
      <div className="pet-avatar" style={{ filter: `drop-shadow(0 0 10px ${glowColor})` }}>
        <LineDogAvatar petId={pet.petId} visualState={visualState} />
      </div>
```

- [ ] **Step 5: Remove the avatar background and size the SVG**

Replace the `.pet-avatar` CSS rule with:

```css
        .pet-avatar {
          display: flex;
          align-items: center;
          justify-content: center;
          transition: filter 0.5s ease;
        }

        .line-dog-avatar {
          display: block;
          width: 140px;
          height: 140px;
          overflow: visible;
        }
```

- [ ] **Step 6: Run TypeScript and Vite build verification**

Run:

```powershell
npx tsc --noEmit
npx vite build
```

Expected: both commands pass. Vite writes a production bundle without React or TypeScript errors.

- [ ] **Step 7: Checkpoint**

Confirm that `PetSprite.tsx` no longer contains `parseFrame`, `FRAME_IDLE`, `shapeRendering="crispEdges"`, or `imageRendering: 'pixelated'`. Skip commit because `.git` is absent.

### Task 4: Perform Integrated Verification

**Files:**
- Verify: `src/components/desktop/LineDogAvatar.tsx`
- Verify: `src/components/desktop/PetSprite.tsx`
- Verify: `backend/data/pets/cat_tsundere.json`
- Verify: `backend/data/pets/dog_enthusiastic.json`

- [ ] **Step 1: Run all automated checks**

Run:

```powershell
python -m unittest tests/test_pet_characters.py -v
npx tsc --noEmit
npx vite build
```

Expected: 2 Python tests pass, TypeScript passes, and Vite build completes.

- [ ] **Step 2: Start the local Electron frontend**

Run:

```powershell
npm run dev:electron
```

Expected: Vite starts successfully and the Electron desktop pet window opens through the configured plugin.

- [ ] **Step 3: Check the desktop pets visually**

Verify:

1. 团子 is a white fluffy line dog with an irregular cloud-like silhouette.
2. 麦麦 is a tan drop-ear line dog with a red collar.
3. The semi-transparent square pixel-avatar background is gone.
4. Both names render correctly below their avatars.
5. Idle floating, random blink, speaking mouth toggle, happy jump, sad slowdown, thinking tilt, drag, click, glow, and speech bubbles remain usable.
6. The avatars, badges, and speech bubbles are not clipped.

- [ ] **Step 4: Stop the local frontend and record the result**

Stop the foreground development process with `Ctrl+C`. Summarize the automated checks and the visual observations. Skip commit because `.git` is absent.

