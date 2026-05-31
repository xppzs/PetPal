import React, { useEffect, useState } from 'react'
import { usePetStore } from '../../stores/petStore'

interface GrowthProfile {
  petId: string
  xp: number
  level: number
  interactionCount: number
  eventCounts: Record<string, number>
  createdAt: number | null
  lastInteractionAt: number | null
}

const EVENT_LABELS: Record<string, string> = {
  pet: '轻点',
  chat: '聊天',
  feed: '喂食',
  play: '玩耍',
}

function getBackendHttpUrl() {
  return (window.electronAPI?.getBackendUrl() ?? 'ws://127.0.0.1:8765/ws')
    .replace(/^ws:/, 'http:')
    .replace(/\/ws$/, '')
}

export const GrowthViewer: React.FC = () => {
  const pets = usePetStore((state) => state.pets)
  const petIdsKey = pets.map((pet) => pet.petId).join('|')
  const [profiles, setProfiles] = useState<GrowthProfile[]>([])
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const controller = new AbortController()
    let active = true

    const loadProfiles = async () => {
      try {
        const backendUrl = getBackendHttpUrl()
        const responses = await Promise.all(pets.map(async (pet) => {
          const response = await fetch(
            `${backendUrl}/api/agents/growth/${encodeURIComponent(pet.petId)}`,
            { signal: controller.signal },
          )
          if (!response.ok) {
            throw new Error(`Growth profile request failed: ${response.status}`)
          }
          return await response.json() as GrowthProfile
        }))
        if (active) setProfiles(responses)
      } catch (reason) {
        if (active && (reason as Error).name !== 'AbortError') {
          setError('成长档案暂时无法读取，请稍后再试。')
        }
      } finally {
        if (active) setLoading(false)
      }
    }

    void loadProfiles()
    return () => {
      active = false
      controller.abort()
    }
  }, [petIdsKey])

  if (loading) return <p className="growth-status">正在读取成长档案...</p>
  if (error) return <p className="growth-status growth-error">{error}</p>

  return (
    <div className="growth-viewer">
      <h3>成长档案</h3>
      <p className="growth-desc">每次陪伴都会留下痕迹。档案只保存在本机。</p>
      <div className="growth-grid">
        {profiles.map((profile) => {
          const pet = pets.find((item) => item.petId === profile.petId)
          return (
            <section className="growth-card" key={profile.petId}>
              <div className="growth-heading">
                <strong>{pet?.name ?? profile.petId}</strong>
                <span>Lv.{profile.level}</span>
              </div>
              <p className="growth-xp">{profile.xp} XP</p>
              <p className="growth-total">累计互动 {profile.interactionCount} 次</p>
              <div className="growth-events">
                {Object.entries(EVENT_LABELS).map(([event, label]) => (
                  <span key={event}>{label} {profile.eventCounts[event] ?? 0}</span>
                ))}
              </div>
            </section>
          )
        })}
      </div>

      <style>{`
        .growth-desc, .growth-status {
          color: #6b7280;
          font-size: 13px;
        }
        .growth-error {
          color: #b91c1c;
        }
        .growth-grid {
          display: grid;
          gap: 12px;
          margin-top: 16px;
        }
        .growth-card {
          padding: 16px;
          border: 1px solid #e5e7eb;
          border-radius: 12px;
          background: #fffdf8;
        }
        .growth-heading {
          display: flex;
          justify-content: space-between;
          color: #374151;
        }
        .growth-heading span {
          color: #d97706;
          font-weight: 700;
        }
        .growth-xp {
          color: #92400e;
          font-size: 20px;
          font-weight: 700;
          margin: 12px 0 4px;
        }
        .growth-total {
          color: #6b7280;
          font-size: 13px;
          margin: 0 0 12px;
        }
        .growth-events {
          display: flex;
          flex-wrap: wrap;
          gap: 6px;
        }
        .growth-events span {
          padding: 4px 8px;
          border-radius: 999px;
          background: #fef3c7;
          color: #92400e;
          font-size: 12px;
        }
      `}</style>
    </div>
  )
}
