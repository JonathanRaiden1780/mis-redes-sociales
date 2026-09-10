/** Publish panel for publishing content to social media platforms. */

import { useState } from 'react'
import { Share2, Loader2, CheckCircle, AlertCircle } from 'lucide-react'

interface PublishPanelProps {
  campaignId: number
  contentUrl?: string
  caption?: string
  contentType?: 'image' | 'video'
}

interface PlatformStatus {
  configured: boolean
  label: string
  icon: string
}

export default function PublishPanel({
  campaignId,
  contentUrl,
  caption,
  contentType = 'image',
}: PublishPanelProps) {
  const [publishing, setPublishing] = useState<string | null>(null)
  const [results, setResults] = useState<Record<string, boolean | null>>({})
  const [errors, setErrors] = useState<Record<string, string>>({})

  const platforms: Record<string, PlatformStatus> = {
    instagram: { configured: true, label: 'Instagram', icon: '📷' },
    tiktok: { configured: false, label: 'TikTok', icon: '🎵' },
    facebook: { configured: false, label: 'Facebook', icon: '👥' },
  }

  async function handlePublish(platform: string) {
    setPublishing(platform)
    setErrors((prev) => ({ ...prev, [platform]: '' }))

    try {
      const res = await fetch(`/api/publish/${platform}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          campaign_id: campaignId,
          content_url: contentUrl || '',
          caption: caption || '',
          content_type: contentType,
        }),
      })

      const data = await res.json()
      setResults((prev) => ({ ...prev, [platform]: data.success }))
      if (!data.success && data.error) {
        setErrors((prev) => ({ ...prev, [platform]: data.error }))
      }
    } catch {
      setResults((prev) => ({ ...prev, [platform]: false }))
      setErrors((prev) => ({ ...prev, [platform]: 'Error de conexión' }))
    } finally {
      setPublishing(null)
    }
  }

  if (!campaignId) {
    return (
      <div
        style={{
          background: 'rgba(15, 23, 42, 0.5)',
          border: '1px solid #1e293b',
          borderRadius: '12px',
          padding: '20px',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
          <Share2 style={{ width: '16px', height: '16px', color: '#64748b' }} />
          <h3 style={{ fontSize: '14px', fontWeight: 600, color: '#64748b' }}>
            Publicar en Redes
          </h3>
        </div>
        <p style={{ fontSize: '12px', color: '#64748b' }}>
          Guarda una campaña para habilitar la publicación automática.
        </p>
      </div>
    )
  }

  const hasErrors = Object.keys(errors).some((k) => errors[k])

  return (
    <div
      style={{
        background: 'rgba(15, 23, 42, 0.5)',
        border: '1px solid #1e293b',
        borderRadius: '12px',
        padding: '20px',
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '16px' }}>
        <Share2 style={{ width: '16px', height: '16px', color: '#8b5cf6' }} />
        <h3 style={{ fontSize: '14px', fontWeight: 600, color: 'white' }}>
          Publicar en Redes
        </h3>
        <span
          style={{
            fontSize: '11px',
            padding: '2px 8px',
            borderRadius: '9999px',
            background: 'rgba(139, 92, 246, 0.1)',
            color: '#a78bfa',
          }}
        >
          {contentType === 'video' ? 'Video' : 'Imagen'}
        </span>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
        {Object.entries(platforms).map(([key, platform]) => {
          const result = results[key]
          const isPublishing = publishing === key

          return (
            <button
              key={key}
              onClick={() => handlePublish(key)}
              disabled={!platform.configured || !!isPublishing}
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                width: '100%',
                padding: '12px 16px',
                borderRadius: '8px',
                fontSize: '13px',
                fontWeight: 500,
                background: 'rgba(255, 255, 255, 0.02)',
                border: '1px solid #1e293b',
                color: platform.configured ? '#e2e8f0' : '#64748b',
                cursor: platform.configured ? 'pointer' : 'not-allowed',
                transition: 'all 0.15s ease',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                <span style={{ fontSize: '18px' }}>{platform.icon}</span>
                <span>{platform.label}</span>
                {!platform.configured && (
                  <span style={{ fontSize: '10px', color: '#64748b' }}>(no configurado)</span>
                )}
              </div>
              <div>
                {isPublishing ? (
                  <Loader2 style={{ width: '16px', height: '16px' }} className="animate-spin" />
                ) : result === true ? (
                  <CheckCircle style={{ width: '16px', height: '16px', color: '#34d399' }} />
                ) : result === false ? (
                  <AlertCircle style={{ width: '16px', height: '16px', color: '#f87171' }} />
                ) : null}
              </div>
            </button>
          )
        })}
      </div>

      {hasErrors && (
        <div
          style={{
            marginTop: '12px',
            padding: '8px 12px',
            background: 'rgba(239, 68, 68, 0.1)',
            border: '1px solid rgba(239, 68, 68, 0.2)',
            borderRadius: '6px',
          }}
        >
          {Object.keys(errors).map((platform) => {
            const error = errors[platform]
            if (!error) return null
            return (
              <p key={platform} style={{ fontSize: '11px', color: '#f87171' }}>
                {platform}: {error}
              </p>
            )
          })}
        </div>
      )}
    </div>
  )
}
