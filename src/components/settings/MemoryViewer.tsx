import React, { useState, useEffect } from 'react'

interface MemoryViewerProps {
  settings: any
}

interface MemoryStats {
  episodes: number
  atomic_facts: number
  conversations: number
  foresight: number
}

interface Episode {
  id: string
  pet_id: string
  timestamp: number
  summary: string
  importance: number
  turn_count: number
}

interface Fact {
  id: string
  pet_id: string
  fact: string
  category: string
  confidence: number
  created_at: number
}

export const MemoryViewer: React.FC<MemoryViewerProps> = () => {
  const [activeTab, setActiveTab] = useState<'stats' | 'episodes' | 'facts'>('stats')
  const [stats, setStats] = useState<MemoryStats | null>(null)
  const [episodes, setEpisodes] = useState<Episode[]>([])
  const [facts, setFacts] = useState<Fact[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  // Fetch memory stats from backend
  const fetchStats = async () => {
    setLoading(true)
    setError(null)
    try {
      const resp = await fetch('http://127.0.0.1:8765/api/memory/stats/cat_tsundere_01')
      if (resp.ok) {
        const data = await resp.json()
        setStats(data)
      } else {
        setError('无法获取记忆统计')
      }
    } catch (err) {
      setError('后端服务未连接')
    }
    setLoading(false)
  }

  // Fetch episodes
  const fetchEpisodes = async () => {
    setLoading(true)
    setError(null)
    try {
      const resp = await fetch('http://127.0.0.1:8765/api/memory/episodes/cat_tsundere_01?limit=20')
      if (resp.ok) {
        const data = await resp.json()
        setEpisodes(data)
      } else {
        setError('无法获取情节记忆')
      }
    } catch (err) {
      setError('后端服务未连接')
    }
    setLoading(false)
  }

  // Fetch facts
  const fetchFacts = async () => {
    setLoading(true)
    setError(null)
    try {
      const resp = await fetch('http://127.0.0.1:8765/api/memory/facts/cat_tsundere_01?limit=50')
      if (resp.ok) {
        const data = await resp.json()
        setFacts(data)
      } else {
        setError('无法获取事实记忆')
      }
    } catch (err) {
      setError('后端服务未连接')
    }
    setLoading(false)
  }

  useEffect(() => {
    if (activeTab === 'stats') fetchStats()
    if (activeTab === 'episodes') fetchEpisodes()
    if (activeTab === 'facts') fetchFacts()
  }, [activeTab])

  return (
    <div className="memory-viewer">
      <h3>🧠 记忆系统</h3>
      <p className="section-desc">查看和管理宠物的记忆。</p>

      {/* Sub-tabs */}
      <div className="memory-tabs">
        <button
          className={`memory-tab ${activeTab === 'stats' ? 'active' : ''}`}
          onClick={() => setActiveTab('stats')}
        >
          📊 统计
        </button>
        <button
          className={`memory-tab ${activeTab === 'episodes' ? 'active' : ''}`}
          onClick={() => setActiveTab('episodes')}
        >
          📖 情节
        </button>
        <button
          className={`memory-tab ${activeTab === 'facts' ? 'active' : ''}`}
          onClick={() => setActiveTab('facts')}
        >
          💡 事实
        </button>
      </div>

      {/* Content */}
      <div className="memory-content">
        {loading && <div className="memory-loading">加载中...</div>}

        {error && (
          <div className="memory-error">
            <p>⚠️ {error}</p>
            <p className="hint">请确保后端服务正在运行</p>
          </div>
        )}

        {activeTab === 'stats' && stats && (
          <div className="stats-grid">
            <StatCard icon="📖" label="情节记忆" value={stats.episodes} />
            <StatCard icon="💡" label="原子事实" value={stats.atomic_facts} />
            <StatCard icon="💬" label="对话消息" value={stats.conversations} />
            <StatCard icon="🔮" label="前瞻预测" value={stats.foresight} />
          </div>
        )}

        {activeTab === 'stats' && !stats && !loading && (
          <div className="memory-empty">
            <p>暂无记忆数据</p>
            <p className="hint">和宠物多聊聊天，记忆会慢慢积累哦！</p>
          </div>
        )}

        {activeTab === 'episodes' && episodes.length > 0 && (
          <div className="episode-list">
            {episodes.map((ep) => (
              <div key={ep.id} className="episode-card">
                <div className="episode-header">
                  <span className="episode-importance">
                    {ep.importance > 0.7 ? '⭐' : ep.importance > 0.4 ? '📌' : '📝'}
                  </span>
                  <span className="episode-time">
                    {new Date(ep.timestamp * 1000).toLocaleString('zh-CN', {
                      month: 'short', day: 'numeric',
                      hour: '2-digit', minute: '2-digit',
                    })}
                  </span>
                </div>
                <div className="episode-summary">{ep.summary}</div>
                <div className="episode-meta">{ep.turn_count} 轮对话</div>
              </div>
            ))}
          </div>
        )}

        {activeTab === 'episodes' && episodes.length === 0 && !loading && (
          <div className="memory-empty">
            <p>还没有情节记忆</p>
            <p className="hint">每 5 轮对话会自动提取一段情节记忆。</p>
          </div>
        )}

        {activeTab === 'facts' && facts.length > 0 && (
          <div className="fact-list">
            {facts.map((fact) => (
              <div key={fact.id} className="fact-card">
                <div className="fact-header">
                  <span className="fact-category">{fact.category}</span>
                  <span className="fact-confidence">
                    置信度: {Math.round(fact.confidence * 100)}%
                  </span>
                </div>
                <div className="fact-text">{fact.fact}</div>
                <div className="fact-time">
                  {new Date(fact.created_at * 1000).toLocaleString('zh-CN', {
                    month: 'short', day: 'numeric',
                    hour: '2-digit', minute: '2-digit',
                  })}
                </div>
              </div>
            ))}
          </div>
        )}

        {activeTab === 'facts' && facts.length === 0 && !loading && !error && (
          <div className="memory-empty">
            <p>还没有事实记忆</p>
            <p className="hint">系统会自动从对话中提取关于主人的事实。</p>
          </div>
        )}
      </div>

      <style>{`
        .memory-viewer h3 {
          font-size: 16px;
          font-weight: 600;
          margin: 0 0 4px;
          color: #1f2937;
        }

        .memory-tabs {
          display: flex;
          gap: 4px;
          margin-bottom: 16px;
          background: #f1f5f9;
          border-radius: 8px;
          padding: 3px;
        }

        .memory-tab {
          flex: 1;
          padding: 8px 12px;
          border: none;
          border-radius: 6px;
          background: transparent;
          font-size: 12px;
          cursor: pointer;
          transition: all 0.2s;
          color: #64748b;
        }

        .memory-tab:hover {
          color: #1f2937;
        }

        .memory-tab.active {
          background: white;
          color: #6366f1;
          box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
          font-weight: 500;
        }

        .memory-content {
          min-height: 200px;
        }

        .memory-loading {
          text-align: center;
          padding: 40px;
          color: #94a3b8;
        }

        .stats-grid {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 10px;
        }

        .stat-card {
          background: #f8fafc;
          border: 1px solid #e2e8f0;
          border-radius: 12px;
          padding: 16px;
          text-align: center;
        }

        .stat-icon {
          font-size: 24px;
          margin-bottom: 6px;
        }

        .stat-value {
          font-size: 28px;
          font-weight: 700;
          color: #1f2937;
        }

        .stat-label {
          font-size: 12px;
          color: #94a3b8;
          margin-top: 2px;
        }

        .episode-list {
          display: flex;
          flex-direction: column;
          gap: 8px;
          max-height: 300px;
          overflow-y: auto;
        }

        .episode-card {
          background: #f8fafc;
          border: 1px solid #e2e8f0;
          border-radius: 10px;
          padding: 12px;
        }

        .episode-header {
          display: flex;
          align-items: center;
          justify-content: space-between;
          margin-bottom: 6px;
        }

        .episode-importance {
          font-size: 14px;
        }

        .episode-time {
          font-size: 11px;
          color: #94a3b8;
        }

        .episode-summary {
          font-size: 13px;
          color: #374151;
          line-height: 1.5;
        }

        .episode-meta {
          font-size: 11px;
          color: #94a3b8;
          margin-top: 4px;
        }

        .memory-empty {
          text-align: center;
          padding: 40px 20px;
          color: #94a3b8;
        }

        .memory-empty p {
          margin: 4px 0;
          font-size: 14px;
        }

        .memory-empty .hint {
          font-size: 12px;
          color: #cbd5e1;
        }

        .memory-error {
          text-align: center;
          padding: 20px;
          background: #fef2f2;
          border: 1px solid #fecaca;
          border-radius: 8px;
          color: #991b1b;
        }

        .memory-error p {
          margin: 4px 0;
          font-size: 14px;
        }

        .memory-error .hint {
          font-size: 12px;
          color: #b91c1c;
        }

        .fact-list {
          display: flex;
          flex-direction: column;
          gap: 8px;
          max-height: 300px;
          overflow-y: auto;
        }

        .fact-card {
          background: #f8fafc;
          border: 1px solid #e2e8f0;
          border-radius: 10px;
          padding: 12px;
        }

        .fact-header {
          display: flex;
          align-items: center;
          justify-content: space-between;
          margin-bottom: 6px;
        }

        .fact-category {
          font-size: 11px;
          padding: 2px 8px;
          background: #e0e7ff;
          color: #4338ca;
          border-radius: 10px;
          font-weight: 500;
        }

        .fact-confidence {
          font-size: 11px;
          color: #94a3b8;
        }

        .fact-text {
          font-size: 13px;
          color: #374151;
          line-height: 1.5;
          margin: 6px 0;
        }

        .fact-time {
          font-size: 11px;
          color: #94a3b8;
        }
      `}</style>
    </div>
  )
}

function StatCard({ icon, label, value }: { icon: string; label: string; value: number }) {
  return (
    <div className="stat-card">
      <div className="stat-icon">{icon}</div>
      <div className="stat-value">{value}</div>
      <div className="stat-label">{label}</div>
    </div>
  )
}
