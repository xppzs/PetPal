import { create } from 'zustand'
import { PetState, PetCharacter } from '../types/pet'
import { EmotionState } from '../types/wsProtocol'

// Default pets for initial setup
const defaultPets: PetCharacter[] = [
  {
    petId: 'cat_tsundere_01',
    name: '团子',
    animalType: 'dog',
    personalityArchetype: 'tsundere',
    appearance: {
      primaryColor: '#FFFDF7',
      secondaryColor: '#F2EDE3',
      accessories: [],
      size: 'medium',
      emoji: '🐶',
    },
    personality: {
      traits: { openness: 0.305, conscientiousness: 0.7, extraversion: 0.31, agreeableness: 0.405, neuroticism: 0.6 },
      values: ['独立', '忠诚', '整洁'],
      quirks: ['假装不在乎但总是偷偷观察主人', '把桌上的东西推下去吸引注意', '说话简短刻薄，但会偷偷留下礼物'],
      likes: ['小鱼干', '晒太阳', '被忽视后再被接近'],
      dislikes: ['大声噪音', '被抱着', '狗'],
    },
    voice: { ttsProvider: 'edge_tts', voiceId: 'zh-CN-XiaoxiaoNeural', pitch: 1.05, speed: 0.9 },
    initialEmotion: { valence: 0.5, arousal: 0.3, dominance: 0.6, trust: 0.4, energy: 0.5 },
  },
  {
    petId: 'dog_enthusiastic_01',
    name: '麦麦',
    animalType: 'dog',
    personalityArchetype: 'enthusiastic',
    appearance: {
      primaryColor: '#E7D2AA',
      secondaryColor: '#F47F78',
      accessories: ['red_collar'],
      size: 'medium',
      emoji: '🐶',
    },
    personality: {
      traits: { openness: 0.7, conscientiousness: 0.4, extraversion: 0.9, agreeableness: 0.8, neuroticism: 0.3 },
      values: ['忠诚', '友谊', '快乐'],
      quirks: ['见到主人就疯狂摇尾巴', '喜欢叼东西给主人', '对所有人都很友善'],
      likes: ['散步', '玩球', '被摸头', '零食'],
      dislikes: ['被独自留下', '打雷', '猫（但其实很好奇）'],
    },
    voice: { ttsProvider: 'edge_tts', voiceId: 'zh-CN-YunxiNeural', pitch: 1.1, speed: 1.1 },
    initialEmotion: { valence: 0.7, arousal: 0.6, dominance: 0.4, trust: 0.8, energy: 0.7 },
  },
]

function createPetState(pet: PetCharacter): PetState {
  return {
    petId: pet.petId,
    name: pet.name,
    animalType: pet.animalType,
    agentState: 'idle',
    emotion: {
      ...pet.initialEmotion,
      primaryEmotion: 'neutral',
    },
    currentSpeech: null,
    position: { x: 0, y: 0 },
  }
}

interface PetStore {
  pets: PetState[]
  characters: PetCharacter[]

  // Actions
  initializePets: () => void
  addPet: (character: PetCharacter) => void
  removePet: (petId: string) => void
  setPetEmotion: (petId: string, emotion: Partial<EmotionState>) => void
  setPetState: (petId: string, state: PetState['agentState']) => void
  setPetSpeech: (petId: string, speech: string | null) => void
  setPetPosition: (petId: string, position: { x: number; y: number }) => void
}

export const usePetStore = create<PetStore>((set) => ({
  pets: defaultPets.map(createPetState),
  characters: defaultPets,

  initializePets: () => {
    set({ pets: defaultPets.map(createPetState) })
  },

  addPet: (character) => {
    set((state) => ({
      pets: [...state.pets, createPetState(character)],
      characters: [...state.characters, character],
    }))
  },

  removePet: (petId) => {
    set((state) => ({
      pets: state.pets.filter((p) => p.petId !== petId),
      characters: state.characters.filter((c) => c.petId !== petId),
    }))
  },

  setPetEmotion: (petId, emotion) => {
    set((state) => ({
      pets: state.pets.map((p) =>
        p.petId === petId ? { ...p, emotion: { ...p.emotion, ...emotion } } : p
      ),
    }))
  },

  setPetState: (petId, agentState) => {
    set((state) => ({
      pets: state.pets.map((p) =>
        p.petId === petId ? { ...p, agentState } : p
      ),
    }))
  },

  setPetSpeech: (petId, speech) => {
    set((state) => ({
      pets: state.pets.map((p) =>
        p.petId === petId ? { ...p, currentSpeech: speech } : p
      ),
    }))
  },

  setPetPosition: (petId, position) => {
    set((state) => ({
      pets: state.pets.map((p) =>
        p.petId === petId ? { ...p, position } : p
      ),
    }))
  },
}))
