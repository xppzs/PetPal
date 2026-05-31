import { create } from 'zustand'

interface SettingsState {
  // LLM
  llmProvider: 'dashscope' | 'openai' | 'ollama'
  dashscopeApiKey: string
  dashscopeModel: string

  // TTS
  ttsEnabled: boolean
  ttsVoice: string

  // UI
  theme: 'light' | 'dark'
  chatPanelPosition: 'left' | 'right'
  showEmotions: boolean

  // Actions
  setSetting: <K extends keyof SettingsState>(key: K, value: SettingsState[K]) => void
  loadSettings: () => void
  saveSettings: () => void
}

export const useSettingsStore = create<SettingsState>((set, get) => ({
  llmProvider: 'dashscope',
  dashscopeApiKey: '',
  dashscopeModel: 'qwen-max',
  ttsEnabled: false,
  ttsVoice: 'zh-CN-XiaoxiaoNeural',
  theme: 'light',
  chatPanelPosition: 'right',
  showEmotions: true,

  setSetting: (key, value) => {
    set({ [key]: value })
    get().saveSettings()
  },

  loadSettings: () => {
    try {
      const stored = localStorage.getItem('petpal-settings')
      if (stored) {
        const parsed = JSON.parse(stored)
        set(parsed)
      }
    } catch {
      // Use defaults
    }
  },

  saveSettings: () => {
    const state = get()
    const toSave = {
      llmProvider: state.llmProvider,
      dashscopeApiKey: state.dashscopeApiKey,
      dashscopeModel: state.dashscopeModel,
      ttsEnabled: state.ttsEnabled,
      ttsVoice: state.ttsVoice,
      theme: state.theme,
      chatPanelPosition: state.chatPanelPosition,
      showEmotions: state.showEmotions,
    }
    localStorage.setItem('petpal-settings', JSON.stringify(toSave))
  },
}))
