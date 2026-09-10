/** Video history screen component. */

import { useState, useEffect } from 'react'
import { Film, Trash2, Play, TrendingUp, Clock, CheckCircle, XCircle } from 'lucide-react'

interface VideoRecord {
  id: number
  task_id: string
  topic: string
  script: string
  video_url: string
  duration: number
  state: string
  ai_enhanced: boolean
  ai_model: string
  bgm_used: boolean
  created_at: string
  error: string
}

interface Stats {
  total: number
  completed: number
  failed: number
  total_duration: number
  success_rate: number
}

export default function VideoHistoryScreen() {
  const [videos, setVideos] = useState<VideoRecord[]>([])
  const [stats, setStats] = useState<Stats | null>(null)
  const [loading, setLoading] = useState(true)
  const [selectedVideo, setSelectedVideo] = useState<VideoRecord | null>(null)

  useEffect(() => {
    loadVideos()
    loadStats()
  }, [])

  async function loadVideos() {
    try {
      const res = await fetch('/api/videos/history?limit=50')
      const data = await res.json()
      setVideos(data.videos || [])
    } catch (err) {
      console.error('Failed to load videos:', err)
    } finally {
      setLoading(false)
    }
  }

  async function loadStats() {
    try {
      const res = await fetch('/api/videos/history/stats')
      const data = await res.json()
      setStats(data)
    } catch (err) {
      console.error('Failed to load stats:', err)
    }
  }

  async function handleDelete(taskId: string) {
    if (!confirm('¿Eliminar este video del historial?')) return
    try {
      await fetch(`/api/videos/history/${taskId}`, { method: 'DELETE' })
      loadVideos()
      loadStats()
    } catch (err) {
      console.error('Failed to delete:', err)
    }
  }

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', padding: '48px' }}>
        <div style={{ width: '40px', height: '40px', border: '3px solid rgba(139, 92, 246, 0.3)', borderTopColor: '#8b5cf6', borderRadius: '50%', animation: 'spin 1s linear infinite' }} />
      </div>
    )
  }

  return (
    <div>
      <h1 style={{ fontSize: '24px', fontWeight: 700, color: 'white', marginBottom: '8px' }}>
        Historial de Videos
      </h1>
      <p style={{ fontSize: '14px', color: '#64748b', marginBottom: '24px' }}>
        Todos los videos generados con IA
      </p>

      {/* Stats */}
      {stats && (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '16px', marginBottom: '24px' }}>
          <StatCard icon={<Film size={20} />} label="Total" value={stats.total} color="#8b5cf6" />
          <StatCard icon={<CheckCircle size={20} />} label="Completados" value={stats.completed} color="#10b981" />
          <StatCard icon={<Clock size={20} />} label="Duración" value={`${stats.total_duration}s`} color="#f59e0b" />
          <StatCard icon={<TrendingUp size={20} />} label="Éxito" value={`${stats.success_rate}%`} color="#3b82f6" />
        </div>
      )}

      {/* Video list */}
      {videos.length === 0 ? (
        <div style={{ background: 'rgba(15, 23, 42, 0.5)', border: '1px solid #1e293b', borderRadius: '12px', padding: '48px', textAlign: 'center' }}>
          <Film style={{ width: '48px', height: '48px', color: '#64748b', margin: '0 auto 16px' }} />
          <h3 style={{ fontSize: '16px', fontWeight: 600, color: 'white', marginBottom: '4px' }}>
            No hay videos aún
          </h3>
          <p style={{ fontSize: '13px', color: '#64748b' }}>
            Genera tu primer video desde el Dashboard
          </p>
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '16px' }}>
          {videos.map((video) => (
            <VideoCard
              key={video.task_id}
              video={video}
              onSelect={() => setSelectedVideo(video)}
              onDelete={() => handleDelete(video.task_id)}
            />
          ))}
        </div>
      )}

      {/* Video modal */}
      {selectedVideo && (
        <div
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            background: 'rgba(0, 0, 0, 0.8)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 100,
            padding: '24px',
          }}
          onClick={() => setSelectedVideo(null)}
        >
          <div
            style={{
              background: '#1e293b',
              borderRadius: '12px',
              padding: '24px',
              maxWidth: '400px',
              width: '100%',
            }}
            onClick={(e) => e.stopPropagation()}
          >
            <h3 style={{ fontSize: '16px', fontWeight: 600, color: 'white', marginBottom: '16px' }}>
              {selectedVideo.topic || 'Video'}
            </h3>
            {selectedVideo.video_url && (
              <video
                src={selectedVideo.video_url}
                controls
                style={{ width: '100%', borderRadius: '8px', marginBottom: '16px' }}
              />
            )}
            <p style={{ fontSize: '12px', color: '#94a3b8', marginBottom: '8px' }}>
              {selectedVideo.script?.slice(0, 100)}...
            </p>
            <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
              {selectedVideo.ai_enhanced && (
                <span style={{ fontSize: '10px', padding: '2px 6px', borderRadius: '4px', background: 'rgba(139, 92, 246, 0.1)', color: '#a78bfa' }}>
                  ✨ {selectedVideo.ai_model}
                </span>
              )}
              {selectedVideo.bgm_used && (
                <span style={{ fontSize: '10px', padding: '2px 6px', borderRadius: '4px', background: 'rgba(16, 185, 129, 0.1)', color: '#34d399' }}>
                  🎵 Con música
                </span>
              )}
            </div>
            <button
              onClick={() => setSelectedVideo(null)}
              style={{
                marginTop: '16px',
                width: '100%',
                padding: '8px',
                borderRadius: '6px',
                background: 'rgba(255, 255, 255, 0.05)',
                border: '1px solid #1e293b',
                color: '#94a3b8',
                cursor: 'pointer',
              }}
            >
              Cerrar
            </button>
          </div>
        </div>
      )}
    </div>
  )
}

function StatCard({ icon, label, value, color }: { icon: React.ReactNode; label: string; value: string | number; color: string }) {
  return (
    <div style={{ background: 'rgba(15, 23, 42, 0.5)', border: '1px solid #1e293b', borderRadius: '12px', padding: '16px' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
        <span style={{ color }}>{icon}</span>
        <span style={{ fontSize: '12px', color: '#64748b' }}>{label}</span>
      </div>
      <p style={{ fontSize: '24px', fontWeight: 700, color: 'white' }}>{value}</p>
    </div>
  )
}

function VideoCard({ video, onSelect, onDelete }: { video: VideoRecord; onSelect: () => void; onDelete: () => void }) {
  return (
    <div
      style={{
        background: 'rgba(15, 23, 42, 0.5)',
        border: '1px solid #1e293b',
        borderRadius: '12px',
        overflow: 'hidden',
        cursor: 'pointer',
      }}
      onClick={onSelect}
    >
      {/* Thumbnail */}
      <div style={{ background: 'rgba(0, 0, 0, 0.3)', aspectRatio: '9/16', maxHeight: '150px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        {video.video_url ? (
          <video src={video.video_url} style={{ width: '100%', height: '100%', objectFit: 'contain' }} />
        ) : (
          <Film style={{ width: '32px', height: '32px', color: '#64748b' }} />
        )}
      </div>

      {/* Info */}
      <div style={{ padding: '12px' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '4px' }}>
          <h4 style={{ fontSize: '12px', fontWeight: 600, color: 'white', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', flex: 1 }}>
            {video.topic || 'Sin título'}
          </h4>
          <button
            onClick={(e) => { e.stopPropagation(); onDelete() }}
            style={{ padding: '4px', background: 'transparent', border: 'none', color: '#71717a', cursor: 'pointer' }}
          >
            <Trash2 style={{ width: '12px', height: '12px' }} />
          </button>
        </div>

        {/* Status */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
          {video.state === 'completed' ? (
            <>
              <CheckCircle style={{ width: '10px', height: '10px', color: '#34d399' }} />
              <span style={{ fontSize: '10px', color: '#34d399' }}>Completado</span>
            </>
          ) : video.state === 'failed' ? (
            <>
              <XCircle style={{ width: '10px', height: '10px', color: '#f87171' }} />
              <span style={{ fontSize: '10px', color: '#f87171' }}>Fallido</span>
            </>
          ) : (
            <span style={{ fontSize: '10px', color: '#a78bfa' }}>{video.state}</span>
          )}
          {video.ai_enhanced && <span style={{ fontSize: '10px', color: '#a78bfa' }}>✨</span>}
          {video.bgm_used && <span style={{ fontSize: '10px' }}>🎵</span>}
        </div>

        <p style={{ fontSize: '10px', color: '#64748b', marginTop: '4px' }}>
          {video.created_at?.slice(0, 10)}
        </p>
      </div>
    </div>
  )
}
