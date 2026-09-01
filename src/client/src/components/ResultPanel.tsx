import type { AmplifyResponse } from '../types'
import { Copy, Check, Sparkles, Image, Loader2 } from 'lucide-react'
import { useState } from 'react'

interface ResultPanelProps {
  result: AmplifyResponse
  onGenerateImage?: () => void
  generating?: boolean
  generatedImageUrl?: string | null
}

export default function ResultPanel({ result, onGenerateImage, generating, generatedImageUrl }: ResultPanelProps) {
  const [copied, setCopied] = useState<string | null>(null)

  function copyToClipboard(text: string, id: string) {
    navigator.clipboard.writeText(text)
    setCopied(id)
    setTimeout(() => setCopied(null), 2000)
  }

  return (
    <div style={{
      background: 'rgba(15, 23, 42, 0.5)',
      border: '1px solid #1e293b',
      borderRadius: '12px',
      padding: '24px'
    }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Sparkles style={{ width: '16px', height: '16px', color: '#8b5cf6' }} />
          <h2 style={{ fontSize: '14px', fontWeight: 600, color: 'white' }}>Resultado</h2>
        </div>
        <div style={{ display: 'flex', gap: '8px' }}>
          {result.llm_enhanced && (
            <span style={{
              display: 'inline-flex',
              alignItems: 'center',
              padding: '2px 8px',
              borderRadius: '4px',
              fontSize: '11px',
              fontWeight: 500,
              background: 'rgba(139, 92, 246, 0.1)',
              color: '#a78bfa'
            }}>
              ✨ LLM
            </span>
          )}
          <span style={{
            display: 'inline-flex',
            alignItems: 'center',
            padding: '2px 8px',
            borderRadius: '4px',
            fontSize: '11px',
            fontWeight: 500,
            background: 'rgba(16, 185, 129, 0.1)',
            color: '#34d399'
          }}>
            Generado
          </span>
        </div>
      </div>
      
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '12px', marginBottom: '16px' }}>
        <div style={{ background: 'rgba(255,255,255,0.03)', padding: '12px', borderRadius: '8px' }}>
          <p style={{ fontSize: '11px', color: '#475569', marginBottom: '2px' }}>Venta</p>
          <p style={{ fontSize: '13px', fontWeight: 500, color: 'white' }}>{result.sale_type}</p>
        </div>
        <div style={{ background: 'rgba(255,255,255,0.03)', padding: '12px', borderRadius: '8px' }}>
          <p style={{ fontSize: '11px', color: '#475569', marginBottom: '2px' }}>Emoción</p>
          <p style={{ fontSize: '13px', fontWeight: 500, color: 'white' }}>{result.emotion}</p>
        </div>
        <div style={{ background: 'rgba(255,255,255,0.03)', padding: '12px', borderRadius: '8px' }}>
          <p style={{ fontSize: '11px', color: '#475569', marginBottom: '2px' }}>Tono</p>
          <p style={{ fontSize: '13px', fontWeight: 500, color: 'white' }}>{result.tone}</p>
        </div>
        <div style={{ background: 'rgba(255,255,255,0.03)', padding: '12px', borderRadius: '8px' }}>
          <p style={{ fontSize: '11px', color: '#475569', marginBottom: '2px' }}>Estilo</p>
          <p style={{ fontSize: '13px', fontWeight: 500, color: 'white' }}>{result.style}</p>
        </div>
      </div>

      {/* Caption para publicación */}
      {result.caption && (
        <div style={{ marginBottom: '16px' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
            <p style={{ fontSize: '12px', fontWeight: 500, color: '#94a3b8' }}>Caption para Publicación</p>
            <button
              onClick={() => copyToClipboard(result.caption, 'caption')}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '4px',
                padding: '4px 8px',
                borderRadius: '4px',
                border: '1px solid #1e293b',
                background: 'transparent',
                color: '#64748b',
                fontSize: '11px',
                cursor: 'pointer'
              }}
            >
              {copied === 'caption' ? <Check style={{ width: '12px', height: '12px', color: '#34d399' }} /> : <Copy style={{ width: '12px', height: '12px' }} />}
              {copied === 'caption' ? 'Copiado' : 'Copiar'}
            </button>
          </div>
          <div style={{
            background: 'rgba(16, 185, 129, 0.05)',
            border: '1px solid rgba(16, 185, 129, 0.2)',
            borderRadius: '8px',
            padding: '12px'
          }}>
            <p style={{ fontSize: '13px', color: '#cbd5e1', lineHeight: '1.6' }}>{result.caption}</p>
          </div>
        </div>
      )}

      {/* Prompt mejorado */}
      <div style={{ marginBottom: '16px' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
          <p style={{ fontSize: '12px', fontWeight: 500, color: '#94a3b8' }}>Prompt Mejorado (para generación de imagen)</p>
          <button
            onClick={() => copyToClipboard(result.image_prompt, 'prompt')}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '4px',
              padding: '4px 8px',
              borderRadius: '4px',
              border: '1px solid #1e293b',
              background: 'transparent',
              color: '#64748b',
              fontSize: '11px',
              cursor: 'pointer'
            }}
          >
            {copied === 'prompt' ? <Check style={{ width: '12px', height: '12px', color: '#34d399' }} /> : <Copy style={{ width: '12px', height: '12px' }} />}
            {copied === 'prompt' ? 'Copiado' : 'Copiar'}
          </button>
        </div>
        <div style={{
          background: 'rgba(139, 92, 246, 0.05)',
          border: '1px solid rgba(139, 92, 246, 0.2)',
          borderRadius: '8px',
          padding: '12px'
        }}>
          <p style={{ fontSize: '13px', color: '#cbd5e1', lineHeight: '1.6' }}>{result.image_prompt}</p>
        </div>
      </div>

      {/* Text Overlay */}
      <div style={{ marginBottom: '16px' }}>
        <p style={{ fontSize: '12px', fontWeight: 500, color: '#94a3b8', marginBottom: '8px' }}>Texto en Pantalla</p>
        <div style={{
          background: 'rgba(255,255,255,0.03)',
          border: '1px solid #1e293b',
          borderRadius: '8px',
          padding: '12px',
          textAlign: 'center'
        }}>
          <p style={{
            fontSize: '24px',
            fontWeight: 700,
            color: '#f5e6ca',
            textShadow: '0 2px 4px rgba(0,0,0,0.5)',
            letterSpacing: '2px'
          }}>{result.text_overlay}</p>
        </div>
      </div>

      {/* Color Palette */}
      <div style={{ marginBottom: '16px' }}>
        <p style={{ fontSize: '12px', fontWeight: 500, color: '#94a3b8', marginBottom: '8px' }}>Paleta de Colores</p>
        <div style={{ display: 'flex', gap: '8px' }}>
          {result.color_palette.map((color, i) => (
            <div key={i} style={{ flex: '1', textAlign: 'center' }}>
              <div style={{
                width: '100%',
                height: '32px',
                borderRadius: '6px',
                background: color,
                border: '1px solid rgba(255,255,255,0.1)'
              }} />
              <p style={{ fontSize: '10px', color: '#64748b', marginTop: '4px' }}>{color}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Video Script */}
      <div style={{ marginBottom: '16px' }}>
        <p style={{ fontSize: '12px', fontWeight: 500, color: '#94a3b8', marginBottom: '8px' }}>Guion de Video</p>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          {result.video_script.map((scene, i) => (
            <div key={i} style={{
              background: 'rgba(255,255,255,0.03)',
              border: '1px solid #1e293b',
              borderRadius: '6px',
              padding: '10px'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                <span style={{
                  fontSize: '10px',
                  fontWeight: 600,
                  color: '#8b5cf6',
                  background: 'rgba(139, 92, 246, 0.1)',
                  padding: '2px 6px',
                  borderRadius: '3px'
                }}>{scene.time}</span>
                <span style={{ fontSize: '12px', fontWeight: 500, color: 'white' }}>{scene.scene}</span>
              </div>
              <p style={{ fontSize: '12px', color: '#94a3b8' }}>{scene.description}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Hashtags */}
      <div style={{ marginBottom: '16px' }}>
        <p style={{ fontSize: '12px', fontWeight: 500, color: '#94a3b8', marginBottom: '8px' }}>Hashtags</p>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
          {result.hashtags.map((tag, i) => (
            <span key={i} style={{
              fontSize: '11px',
              padding: '4px 8px',
              borderRadius: '4px',
              background: 'rgba(139, 92, 246, 0.1)',
              color: '#a78bfa',
              border: '1px solid rgba(139, 92, 246, 0.2)'
            }}>#{tag}</span>
          ))}
        </div>
      </div>

      {/* Generate Image Button */}
      {onGenerateImage && (
        <div style={{ marginTop: '16px', paddingTop: '16px', borderTop: '1px solid #1e293b' }}>
          <button
            onClick={onGenerateImage}
            disabled={generating}
            style={{
              width: '100%',
              padding: '12px',
              borderRadius: '8px',
              border: 'none',
              background: generating ? '#1e293b' : 'linear-gradient(135deg, #8b5cf6 0%, #6366f1 100%)',
              color: 'white',
              fontSize: '13px',
              fontWeight: 600,
              cursor: generating ? 'not-allowed' : 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '8px',
              opacity: generating ? 0.7 : 1
            }}
          >
            {generating ? (
              <>
                <Loader2 style={{ width: '16px', height: '16px' }} className="animate-spin" />
                Generando imagen...
              </>
            ) : (
              <>
                <Image style={{ width: '16px', height: '16px' }} />
                Generar Imagen con IA
              </>
            )}
          </button>
        </div>
      )}

      {/* Generated Image */}
      {generatedImageUrl && (
        <div style={{ marginTop: '16px' }}>
          <p style={{ fontSize: '12px', fontWeight: 500, color: '#94a3b8', marginBottom: '8px' }}>Imagen Generada</p>
          <div style={{
            background: 'rgba(0,0,0,0.3)',
            borderRadius: '8px',
            overflow: 'hidden',
            border: '1px solid #1e293b'
          }}>
            <img
              src={`http://localhost:8000${generatedImageUrl}`}
              alt="Generated content"
              style={{
                width: '100%',
                height: 'auto',
                display: 'block',
                maxHeight: '400px',
                objectFit: 'contain'
              }}
            />
          </div>
          <p style={{ fontSize: '11px', color: '#475569', marginTop: '8px', textAlign: 'center' }}>
            Imagen generada con Pollinations.ai (gratuito)
          </p>
        </div>
      )}
    </div>
  )
}