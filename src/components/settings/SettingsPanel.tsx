import React, { useState } from 'react'
import { useSettingsStore } from '../../stores/settingsStore'
import { PetManagement } from '../pet-mgmt/PetManagement'
import { MemoryViewer } from './MemoryViewer'
import { GrowthViewer } from './GrowthViewer'

type SettingsTab = 'llm' | 'voice' | 'pets' | 'memory' | 'growth' | 'about'

interface SettingsPanelProps {
  onClose: () => void
}

export const SettingsPanel: React.FC<SettingsPanelProps> = ({ onClose }) => {
  const [activeTab, setActiveTab] = useState<SettingsTab>('llm')
  const settings = useSettingsStore()

  const tabs: { id: SettingsTab; label: string; icon: string }[] = [
    { id: 'llm', label: 'AI 模型', icon: '🤖' },
    { id: 'voice', label: '语音', icon: '🔊' },
    { id: 'pets', label: '宠物', icon: '🐾' },
    { id: 'memory', label: '记忆', icon: '🧠' },
    { id: 'growth', label: '成长', icon: '🌱' },
    { id: 'about', label: '关于', icon: 'ℹ️' },
  ]

  return (
    <div
      className="settings-overlay"
      onMouseEnter={() => window.electronAPI?.setIgnoreMouseEvents(false)}
      onMouseLeave={() => window.electronAPI?.setIgnoreMouseEvents(true)}
      onClick={onClose}
    >
      <div className="settings-panel" onClick={(e) => e.stopPropagation()}>
        {/* Header */}
        <div className="settings-header">
          <h2>⚙️ 设置</h2>
          <button className="settings-close" onClick={onClose}>✕</button>
        </div>

        {/* Tabs */}
        <div className="settings-tabs">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              className={`settings-tab ${activeTab === tab.id ? 'active' : ''}`}
              onClick={() => setActiveTab(tab.id)}
            >
              <span className="tab-icon">{tab.icon}</span>
              <span className="tab-label">{tab.label}</span>
            </button>
          ))}
        </div>

        {/* Content */}
        <div className="settings-content">
          {activeTab === 'llm' && <LLMSettings settings={settings} />}
          {activeTab === 'voice' && <VoiceSettings settings={settings} />}
          {activeTab === 'pets' && <PetSettings settings={settings} />}
          {activeTab === 'memory' && <MemorySettings settings={settings} />}
          {activeTab === 'growth' && <GrowthViewer />}
          {activeTab === 'about' && <AboutPanel />}
        </div>
      </div>

      <style>{`
        .settings-overlay {
          position: fixed;
          inset: 0;
          background: rgba(0, 0, 0, 0.4);
          display: flex;
          align-items: center;
          justify-content: center;
          z-index: 200;
          animation: fadeIn 0.2s ease;
        }

        @keyframes fadeIn {
          from { opacity: 0; }
          to { opacity: 1; }
        }

        .settings-panel {
          width: 560px;
          max-height: 80vh;
          background: white;
          border-radius: 16px;
          box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);
          display: flex;
          flex-direction: column;
          overflow: hidden;
          animation: slideUp 0.3s ease;
        }

        @keyframes slideUp {
          from { opacity: 0; transform: translateY(20px); }
          to { opacity: 1; transform: translateY(0); }
        }

        .settings-header {
          display: flex;
          align-items: center;
          justify-content: space-between;
          padding: 20px 24px;
          border-bottom: 1px solid #f0f0f0;
        }

        .settings-header h2 {
          font-size: 18px;
          font-weight: 600;
          margin: 0;
          color: #1f2937;
        }

        .settings-close {
          width: 32px;
          height: 32px;
          border: none;
          border-radius: 8px;
          background: #f3f4f6;
          cursor: pointer;
          font-size: 14px;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: all 0.2s;
        }

        .settings-close:hover {
          background: #e5e7eb;
        }

        .settings-tabs {
          display: flex;
          padding: 0 16px;
          border-bottom: 1px solid #f0f0f0;
          gap: 4px;
        }

        .settings-tab {
          padding: 12px 16px;
          border: none;
          background: none;
          cursor: pointer;
          font-size: 13px;
          color: #6b7280;
          border-bottom: 2px solid transparent;
          transition: all 0.2s;
          display: flex;
          align-items: center;
          gap: 6px;
        }

        .settings-tab:hover {
          color: #374151;
        }

        .settings-tab.active {
          color: #6366f1;
          border-bottom-color: #6366f1;
          font-weight: 500;
        }

        .tab-icon {
          font-size: 16px;
        }

        .settings-content {
          padding: 24px;
          overflow-y: auto;
          flex: 1;
        }
      `}</style>
    </div>
  )
}

// ============ LLM Settings ============
function LLMSettings({ settings }: { settings: ReturnType<typeof useSettingsStore.getState> }) {
  const [apiKey, setApiKey] = useState(settings.dashscopeApiKey)
  const [model, setModel] = useState(settings.dashscopeModel)
  const [saved, setSaved] = useState(false)

  const handleSave = () => {
    settings.setSetting('dashscopeApiKey', apiKey)
    settings.setSetting('dashscopeModel', model)
    setSaved(true)
    setTimeout(() => setSaved(false), 2000)
  }

  return (
    <div className="settings-section">
      <h3>🤖 AI 模型配置</h3>
      <p className="section-desc">配置宠物的大脑。使用阿里云千问大模型 API。</p>

      <div className="form-group">
        <label>API Provider</label>
        <select value={settings.llmProvider} onChange={(e) => settings.setSetting('llmProvider', e.target.value as any)}>
          <option value="dashscope">DashScope (千问)</option>
          <option value="openai">OpenAI</option>
          <option value="ollama">Ollama (本地)</option>
        </select>
      </div>

      <div className="form-group">
        <label>API Key</label>
        <input
          type="password"
          value={apiKey}
          onChange={(e) => setApiKey(e.target.value)}
          placeholder="sk-..."
        />
        <span className="form-hint">
          获取 API Key: <a href="https://dashscope.console.aliyun.com/" target="_blank">阿里云百炼平台</a>
        </span>
      </div>

      <div className="form-group">
        <label>模型</label>
        <select value={model} onChange={(e) => setModel(e.target.value)}>
          <option value="qwen-max">qwen-max (最强)</option>
          <option value="qwen-plus">qwen-plus (均衡)</option>
          <option value="qwen-turbo">qwen-turbo (快速)</option>
          <option value="qwen-long">qwen-long (长文本)</option>
        </select>
      </div>

      <button className="save-btn" onClick={handleSave}>
        {saved ? '✅ 已保存' : '💾 保存配置'}
      </button>

      <style>{sectionStyles}</style>
    </div>
  )
}

// ============ Voice Settings ============
function VoiceSettings({ settings }: { settings: ReturnType<typeof useSettingsStore.getState> }) {
  return (
    <div className="settings-section">
      <h3>🔊 语音设置</h3>
      <p className="section-desc">配置宠物的语音输出（Phase 4 功能）。</p>

      <div className="form-group">
        <label>
          <input
            type="checkbox"
            checked={settings.ttsEnabled}
            onChange={(e) => settings.setSetting('ttsEnabled', e.target.checked)}
          />
          {' '}启用语音输出
        </label>
      </div>

      <div className="form-group">
        <label>TTS 语音</label>
        <select
          value={settings.ttsVoice}
          onChange={(e) => settings.setSetting('ttsVoice', e.target.value)}
          disabled={!settings.ttsEnabled}
        >
          <option value="zh-CN-XiaoxiaoNeural">晓晓 (女声)</option>
          <option value="zh-CN-YunxiNeural">云希 (男声)</option>
          <option value="zh-CN-YunjianNeural">云健 (男声)</option>
          <option value="zh-CN-XiaoyiNeural">晓伊 (女声)</option>
        </select>
      </div>

      <div className="coming-soon">
        <span>🚧</span>
        <p>语音功能将在 Phase 4 中实现</p>
      </div>

      <style>{sectionStyles}</style>
    </div>
  )
}

// ============ Pet Settings ============
function PetSettings({ settings }: { settings: ReturnType<typeof useSettingsStore.getState> }) {
  return (
    <div className="settings-section">
      <PetManagement settings={settings} />
      <style>{sectionStyles}</style>
    </div>
  )
}

// ============ Memory Settings ============
function MemorySettings({ settings }: { settings: ReturnType<typeof useSettingsStore.getState> }) {
  return (
    <div className="settings-section">
      <MemoryViewer settings={settings} />
      <style>{sectionStyles}</style>
    </div>
  )
}

// ============ About ============
function AboutPanel() {
  return (
    <div className="settings-section">
      <h3>ℹ️ 关于 PetPal</h3>

      <div className="about-card">
        <div className="about-logo">🐾</div>
        <h4>PetPal</h4>
        <p className="version">v0.1.0</p>
        <p className="desc">AI 桌面宠物 Agent 系统</p>
        <p className="desc">动物外形 + 人类性格 + 长期记忆</p>
      </div>

      <div className="about-links">
        <div className="about-link">
          <span>📖</span>
          <div>
            <strong>参考项目</strong>
            <p>EverOS (记忆架构) + OpenHer (桌面伴侣)</p>
          </div>
        </div>
        <div className="about-link">
          <span>🛠️</span>
          <div>
            <strong>技术栈</strong>
            <p>Electron + React + Python FastAPI + DashScope Qwen</p>
          </div>
        </div>
      </div>

      <style>{sectionStyles}</style>
    </div>
  )
}

// ============ Shared Styles ============
const sectionStyles = `
  .settings-section h3 {
    font-size: 16px;
    font-weight: 600;
    margin: 0 0 4px;
    color: #1f2937;
  }

  .section-desc {
    font-size: 13px;
    color: #6b7280;
    margin: 0 0 20px;
  }

  .form-group {
    margin-bottom: 16px;
  }

  .form-group label {
    display: block;
    font-size: 13px;
    font-weight: 500;
    color: #374151;
    margin-bottom: 6px;
  }

  .form-group input[type="text"],
  .form-group input[type="password"],
  .form-group select {
    width: 100%;
    padding: 10px 12px;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    font-size: 14px;
    outline: none;
    transition: border-color 0.2s;
    font-family: inherit;
  }

  .form-group input:focus,
  .form-group select:focus {
    border-color: #6366f1;
    box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
  }

  .form-group input[type="checkbox"] {
    width: 16px;
    height: 16px;
    accent-color: #6366f1;
  }

  .form-hint {
    display: block;
    font-size: 12px;
    color: #9ca3af;
    margin-top: 4px;
  }

  .form-hint a {
    color: #6366f1;
    text-decoration: none;
  }

  .form-hint a:hover {
    text-decoration: underline;
  }

  .save-btn {
    padding: 10px 20px;
    background: #6366f1;
    color: white;
    border: none;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.2s;
    margin-top: 8px;
  }

  .save-btn:hover {
    background: #4f46e5;
  }

  .coming-soon {
    background: #fefce8;
    border: 1px solid #fef08a;
    border-radius: 12px;
    padding: 24px;
    text-align: center;
    margin-top: 16px;
  }

  .coming-soon span {
    font-size: 32px;
    display: block;
    margin-bottom: 8px;
  }

  .coming-soon p {
    font-size: 14px;
    color: #92400e;
    margin: 4px 0;
  }

  .coming-soon .hint {
    font-size: 12px;
    color: #a16207;
  }

  .about-card {
    text-align: center;
    padding: 24px;
    background: #f8fafc;
    border-radius: 12px;
    margin-bottom: 20px;
  }

  .about-logo {
    font-size: 48px;
    margin-bottom: 8px;
  }

  .about-card h4 {
    font-size: 20px;
    margin: 0;
    color: #1f2937;
  }

  .about-card .version {
    font-size: 12px;
    color: #9ca3af;
    margin: 4px 0;
  }

  .about-card .desc {
    font-size: 13px;
    color: #6b7280;
    margin: 2px 0;
  }

  .about-links {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .about-link {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    padding: 12px;
    background: #f8fafc;
    border-radius: 8px;
  }

  .about-link span {
    font-size: 24px;
  }

  .about-link strong {
    font-size: 13px;
    color: #1f2937;
  }

  .about-link p {
    font-size: 12px;
    color: #6b7280;
    margin: 2px 0 0;
  }
`
