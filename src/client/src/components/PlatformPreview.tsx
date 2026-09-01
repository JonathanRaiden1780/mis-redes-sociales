import { useState } from 'react'
import { Copy, Check, Image, Loader2, Send, Eye } from 'lucide-react'
import type { Platform } from '../types'

interface PlatformPreviewProps {
  platform: Platform & { label?: string }
  prompt: string
  format: string
  hashtags: string[]
  color: string
  campaignId: number
  caption?: string
  textOverlay?: string
  imageUrl?: string | null
}

export default function PlatformPreview({ 
  platform, 
  prompt, 
  format, 
  hashtags, 
  color, 
  campaignId,
  caption,
  textOverlay,
  imageUrl
}: PlatformPreviewProps) {
  const [copied, setCopied] = useState(false)
  const [generating, setGenerating] = useState(false)
  const [localImageUrl, setLocalImageUrl] = useState<string | null>(imageUrl || null)
  const [showPreview, setShowPreview] = useState(false)

  function copyToClipboard(text: string) {
    navigator.clipboard.writeText(text)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  async function generateContent() {
    setGenerating(true)
    try {
      const res = await fetch(`/api/generate/image`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ campaign_id: campaignId, platform: platform.name.toLowerCase() }),
      })
      const data = await res.json()
      if (data.success && data.image_url) {
        setLocalImageUrl(data.image_url)
      }
    } catch (err) {
      console.error(err)
    } finally {
      setGenerating(false)
    }
  }

  const platformIcons: Record<string, string> = {
    instagram: '📷',
    tiktok: '🎵',
    facebook: '👤',
    whatsapp: '💬',
  }

  const formatLabels: Record<string, string> = {
    '9:16': 'Story / Reel',
    '16:9': 'Feed Horizontal',
    '1:1': 'Feed Cuadrado',
  }

  return (
    <div style={{
      background: 'rgba(15, 23, 42, 0.5)',
      border: '1px solid #1e293b',
      borderRadius: '12px',
      overflow: 'hidden'
    }}>
      {/* Header */}
      <div style={{
        padding: '12px 16px',
        borderBottom: '1px solid #1e293b',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span style={{ fontSize: '18px' }}>{platformIcons[platform.name.toLowerCase()] || '📱'}</span>
          <span style={{ fontSize: '13px', fontWeight: 600, color: 'white' }}>{platform.label}</span>
          <span style={{
            fontSize: '10px',
            padding: '2px 6px',
            borderRadius: '4px',
            background: `${color}20`,
            color: color
          }}>{formatLabels[format] || format}</span>
        </div>
        <button
          onClick={() => setShowPreview(!showPreview)}
          style={{
            padding: '4px 8px',
            borderRadius: '4px',
            border: '1px solid #1e293b',
            background: showPreview ? 'rgba(139, 92, 246, 0.2)' : 'transparent',
            color: showPreview ? '#a78bfa' : '#64748b',
            fontSize: '11px',
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            gap: '4px'
          }}
        >
          <Eye style={{ width: '12px', height: '12px' }} />
          Preview
        </button>
      </div>

      {/* Content */}
      <div style={{ padding: '16px' }}>
        {/* Prompt */}
        <div style={{ marginBottom: '12px' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '6px' }}>
            <p style={{ fontSize: '11px', fontWeight: 500, color: '#64748b' }}>Prompt</p>
            <button
              onClick={() => copyToClipboard(prompt)}
              style={{
                padding: '2px 6px',
                borderRadius: '3px',
                border: '1px solid #1e293b',
                background: 'transparent',
                color: '#64748b',
                fontSize: '10px',
                cursor: 'pointer'
              }}
            >
              {copied ? <Check style={{ width: '10px', height: '10px', color: '#34d399' }} /> : <Copy style={{ width: '10px', height: '10px' }} />}
            </button>
          </div>
          <p style={{ fontSize: '12px', color: '#94a3b8', lineHeight: '1.5', maxHeight: '60px', overflow: 'hidden' }}>
            {prompt}
          </p>
        </div>

        {/* Caption */}
        {caption && (
          <div style={{ marginBottom: '12px' }}>
            <p style={{ fontSize: '11px', fontWeight: 500, color: '#64748b', marginBottom: '6px' }}>Caption</p>
            <div style={{
              background: 'rgba(16, 185, 129, 0.05)',
              border: '1px solid rgba(16, 185, 129, 0.2)',
              borderRadius: '6px',
              padding: '8px'
            }}>
              <p style={{ fontSize: '12px', color: '#cbd5e1', lineHeight: '1.5' }}>{caption}</p>
            </div>
          </div>
        )}

        {/* Hashtags */}
        <div style={{ marginBottom: '12px' }}>
          <p style={{ fontSize: '11px', fontWeight: 500, color: '#64748b', marginBottom: '6px' }}>Hashtags</p>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px' }}>
            {hashtags.slice(0, 4).map((tag, i) => (
              <span key={i} style={{
                fontSize: '10px',
                padding: '2px 6px',
                borderRadius: '3px',
                background: 'rgba(139, 92, 246, 0.1)',
                color: '#a78bfa'
              }}>#{tag}</span>
            ))}
          </div>
        </div>

        {/* Generate Button */}
        <button
          onClick={generateContent}
          disabled={generating}
          style={{
            width: '100%',
            padding: '10px',
            borderRadius: '8px',
            border: 'none',
            background: generating ? '#1e293b' : 'linear-gradient(135deg, #8b5cf6 0%, #6366f1 100%)',
            color: 'white',
            fontSize: '12px',
            fontWeight: 600,
            cursor: generating ? 'not-allowed' : 'pointer',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            gap: '6px',
            opacity: generating ? 0.7 : 1
          }}
        >
          {generating ? (
            <>
              <Loader2 style={{ width: '14px', height: '14px' }} className="animate-spin" />
              Generando...
            </>
          ) : (
            <>
              <Image style={{ width: '14px', height: '14px' }} />
              Generar Imagen
            </>
          )}
        </button>
      </div>

      {/* Preview Modal */}
      {showPreview && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0, 0, 0, 0.85)',
          zIndex: 1000,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          padding: '20px'
        }}>
          <div style={{
            background: '#1a1a2e',
            borderRadius: '16px',
            maxWidth: '400px',
            width: '100%',
            maxHeight: '90vh',
            overflow: 'hidden',
            border: '1px solid #2d2d44'
          }}>
            {/* Preview Header */}
            <div style={{
              padding: '16px',
              borderBottom: '1px solid #2d2d44',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <span style={{ fontSize: '20px' }}>{platformIcons[platform.name.toLowerCase()]}</span>
                <span style={{ fontSize: '14px', fontWeight: 600, color: 'white' }}>{platform.label}</span>
              </div>
              <button
                onClick={() => setShowPreview(false)}
                style={{
                  padding: '6px 12px',
                  borderRadius: '6px',
                  border: '1px solid #2d2d44',
                  background: 'transparent',
                  color: '#94a3b8',
                  fontSize: '12px',
                  cursor: 'pointer'
                }}
              >
                ✕ Cerrar
              </button>
            </div>

            {/* Preview Content */}
            <div style={{ padding: '20px' }}>
              {/* Mockup de la publicación */}
              <div style={{
                background: '#0f0f1a',
                borderRadius: '12px',
                overflow: 'hidden',
                border: '1px solid #2d2d44'
              }}>
                {/* Imagen */}
                <div style={{
                  width: '100%',
                  aspectRatio: format === '9:16' ? '9/16' : format === '1:1' ? '1/1' : '16/9',
                  background: localImageUrl 
                    ? `url(http://localhost:8000${localImageUrl}) center/cover no-repeat`
                    : 'linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  position: 'relative',
                  minHeight: '200px'
                }}>
                  {!localImageUrl && (
                    <div style={{ textAlign: 'center', color: '#475569' }}>
                      <Image style={{ width: '32px', height: '32px', marginBottom: '8px' }} />
                      <p style={{ fontSize: '12px' }}>Generar imagen</p>
                    </div>
                  )}
                  {textOverlay && localImageUrl && (
                    <div style={{
                      position: 'absolute',
                      bottom: '20px',
                      left: 0,
                      right: 0,
                      textAlign: 'center'
                    }}>
                      <span style={{
                        fontSize: '24px',
                        fontWeight: 700,
                        color: '#f5e6ca',
                        textShadow: '0 2px 8px rgba(0,0,0,0.8)',
                        letterSpacing: '2px'
                      }}>{textOverlay}</span>
                    </div>
                  )}
                </div>

                {/* Caption area */}
                <div style={{ padding: '16px' }}>
                  <p style={{ fontSize: '13px', color: '#e2e8f0', lineHeight: '1.6', marginBottom: '12px' }}>
                    {caption || 'Sin caption'}
                  </p>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px' }}>
                    {hashtags.map((tag, i) => (
                      <span key={i} style={{
                        fontSize: '11px',
                        color: '#60a5fa'
                      }}>#{tag}</span>
                    ))}
                  </div>
                </div>
              </div>

              {/* Action Buttons */}
              <div style={{ display: 'flex', gap: '12px', marginTop: '16px' }}>
                <button
                  onClick={generateContent}
                  disabled={generating}
                  style={{
                    flex: 1,
                    padding: '12px',
                    borderRadius: '8px',
                    border: '1px solid #2d2d44',
                    background: 'transparent',
                    color: '#94a3b8',
                    fontSize: '12px',
                    fontWeight: 500,
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '6px'
                  }}
                >
                  {generating ? <Loader2 style={{ width: '14px', height: '14px' }} className="animate-spin" /> : <Image style={{ width: '14px', height: '14px' }} />}
                  {generating ? 'Generando...' : 'Regenerar'}
                </button>
                <button
                  style={{
                    flex: 2,
                    padding: '12px',
                    borderRadius: '8px',
                    border: 'none',
                    background: 'linear-gradient(135deg, #8b5cf6 0%, #6366f1 100%)',
                    color: 'white',
                    fontSize: '12px',
                    fontWeight: 600,
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '6px'
                  }}
                >
                  <Send style={{ width: '14px', height: '14px' }} />
                  Publicar en {platform.label}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}