import React from 'react'
import { usePetStore } from '../../stores/petStore'
import { PetCharacter } from '../../types/pet'

interface PetManagementProps {
  settings: any
}

// Available pet templates
const PET_TEMPLATES: Omit<PetCharacter, 'petId'>[] = [
  {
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

export const PetManagement: React.FC<PetManagementProps> = () => {
  const pets = usePetStore((s) => s.pets)
  const characters = usePetStore((s) => s.characters)
  const removePet = usePetStore((s) => s.removePet)
  const addPet = usePetStore((s) => s.addPet)
  const [addingPet, setAddingPet] = React.useState(false)

  const emotionEmoji: Record<string, string> = {
    happy: '😊', excited: '🤩', content: '😌',
    sad: '😢', angry: '😤', anxious: '😰',
    sleepy: '😴', bored: '😑', neutral: '😐',
  }

  const handleAddPet = (template: typeof PET_TEMPLATES[0]) => {
    const newChar: PetCharacter = {
      ...template,
      petId: `${template.animalType}_${template.personalityArchetype}_${Date.now()}`,
    }
    addPet(newChar)
    setAddingPet(false)
  }

  return (
    <div className="pet-management">
      <h3>🐾 我的宠物</h3>
      <p className="section-desc">管理你的桌面宠物。</p>

      {/* Current pets */}
      <div className="pet-list">
        {pets.map((pet) => {
          const emotion = pet.emotion?.primaryEmotion || 'neutral'
          return (
            <div key={pet.petId} className="pet-card">
              <div className="pet-card-header">
                <span className="pet-card-emoji">
                  {pet.animalType === 'cat' ? '🐱' : '🐶'}
                </span>
                <div className="pet-card-info">
                  <div className="pet-card-name">{pet.name}</div>
                  <div className="pet-card-meta">
                    {pet.animalType === 'cat' ? '猫' : '狗'} · {pet.agentState}
                  </div>
                </div>
                <span className="pet-card-emotion" title={emotion}>
                  {emotionEmoji[emotion] || '😐'}
                </span>
              </div>

              {/* Emotion bars */}
              <div className="emotion-bars">
                <EmotionBar label="愉悦" value={pet.emotion?.valence ?? 0.5} min={-1} max={1} color="#f59e0b" />
                <EmotionBar label="兴奋" value={pet.emotion?.arousal ?? 0.3} min={0} max={1} color="#ef4444" />
                <EmotionBar label="信任" value={pet.emotion?.trust ?? 0.5} min={0} max={1} color="#22c55e" />
                <EmotionBar label="精力" value={pet.emotion?.energy ?? 0.5} min={0} max={1} color="#3b82f6" />
              </div>

              {pets.length > 1 && (
                <button
                  className="remove-pet-btn"
                  onClick={() => {
                    if (confirm(`确定要移除 ${pet.name} 吗？`)) {
                      removePet(pet.petId)
                    }
                  }}
                >
                  移除
                </button>
              )}
            </div>
          )
        })}
      </div>

      {/* Add pet button */}
      {!addingPet ? (
        <button className="add-pet-btn" onClick={() => setAddingPet(true)}>
          ➕ 添加宠物
        </button>
      ) : (
        <div className="add-pet-panel">
          <h4>选择宠物类型：</h4>
          <div className="pet-templates">
            {PET_TEMPLATES.map((template, i) => (
              <button
                key={i}
                className="pet-template-card"
                onClick={() => handleAddPet(template)}
              >
                <span className="template-emoji">{template.appearance.emoji}</span>
                <div className="template-name">{template.name}</div>
                <div className="template-desc">
                  {template.personalityArchetype === 'tsundere' ? '傲娇型' : '热情型'}
                </div>
              </button>
            ))}
          </div>
          <button className="cancel-btn" onClick={() => setAddingPet(false)}>
            取消
          </button>
        </div>
      )}

      <style>{`
        .pet-management h3 {
          font-size: 16px;
          font-weight: 600;
          margin: 0 0 4px;
          color: #1f2937;
        }

        .pet-list {
          display: flex;
          flex-direction: column;
          gap: 12px;
          margin-bottom: 16px;
        }

        .pet-card {
          background: #f8fafc;
          border: 1px solid #e2e8f0;
          border-radius: 12px;
          padding: 14px;
        }

        .pet-card-header {
          display: flex;
          align-items: center;
          gap: 10px;
          margin-bottom: 10px;
        }

        .pet-card-emoji {
          font-size: 28px;
        }

        .pet-card-info {
          flex: 1;
        }

        .pet-card-name {
          font-size: 15px;
          font-weight: 600;
          color: #1f2937;
        }

        .pet-card-meta {
          font-size: 12px;
          color: #94a3b8;
        }

        .pet-card-emotion {
          font-size: 24px;
        }

        .emotion-bars {
          display: flex;
          flex-direction: column;
          gap: 4px;
        }

        .emotion-bar {
          display: flex;
          align-items: center;
          gap: 8px;
          font-size: 11px;
          color: #64748b;
        }

        .emotion-bar-label {
          width: 28px;
          text-align: right;
        }

        .emotion-bar-track {
          flex: 1;
          height: 6px;
          background: #e2e8f0;
          border-radius: 3px;
          position: relative;
          overflow: hidden;
        }

        .emotion-bar-fill {
          height: 100%;
          border-radius: 3px;
          transition: width 0.5s ease;
        }

        .emotion-bar-value {
          width: 30px;
          font-size: 10px;
          color: #94a3b8;
        }

        .remove-pet-btn {
          margin-top: 8px;
          width: 100%;
          padding: 6px;
          border: 1px solid #fecaca;
          border-radius: 6px;
          background: #fff5f5;
          color: #ef4444;
          font-size: 12px;
          cursor: pointer;
          transition: all 0.2s;
        }

        .remove-pet-btn:hover {
          background: #fee2e2;
        }

        .add-pet-btn {
          width: 100%;
          padding: 12px;
          border: 2px dashed #cbd5e1;
          border-radius: 12px;
          background: transparent;
          color: #64748b;
          font-size: 14px;
          cursor: pointer;
          transition: all 0.2s;
        }

        .add-pet-btn:hover {
          border-color: #6366f1;
          color: #6366f1;
          background: #eef2ff;
        }

        .add-pet-panel {
          background: #f8fafc;
          border: 1px solid #e2e8f0;
          border-radius: 12px;
          padding: 16px;
        }

        .add-pet-panel h4 {
          font-size: 14px;
          margin: 0 0 12px;
          color: #1f2937;
        }

        .pet-templates {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 8px;
          margin-bottom: 12px;
        }

        .pet-template-card {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 4px;
          padding: 16px 8px;
          border: 2px solid #e2e8f0;
          border-radius: 12px;
          background: white;
          cursor: pointer;
          transition: all 0.2s;
        }

        .pet-template-card:hover {
          border-color: #6366f1;
          box-shadow: 0 2px 8px rgba(99, 102, 241, 0.15);
          transform: translateY(-2px);
        }

        .template-emoji {
          font-size: 32px;
        }

        .template-name {
          font-size: 14px;
          font-weight: 600;
          color: #1f2937;
        }

        .template-desc {
          font-size: 11px;
          color: #94a3b8;
        }

        .cancel-btn {
          width: 100%;
          padding: 8px;
          border: 1px solid #e2e8f0;
          border-radius: 8px;
          background: white;
          color: #64748b;
          font-size: 13px;
          cursor: pointer;
        }

        .cancel-btn:hover {
          background: #f1f5f9;
        }
      `}</style>
    </div>
  )
}

// Emotion bar sub-component
function EmotionBar({ label, value, min, max, color }: {
  label: string; value: number; min: number; max: number; color: string
}) {
  const range = max - min
  const normalized = ((value - min) / range) * 100
  const displayValue = value.toFixed(2)

  return (
    <div className="emotion-bar">
      <span className="emotion-bar-label">{label}</span>
      <div className="emotion-bar-track">
        <div
          className="emotion-bar-fill"
          style={{
            width: `${Math.max(0, Math.min(100, normalized))}%`,
            backgroundColor: color,
          }}
        />
      </div>
      <span className="emotion-bar-value">{displayValue}</span>
    </div>
  )
}
