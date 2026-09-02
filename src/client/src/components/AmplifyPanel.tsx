import { useState } from 'react'
import { Sparkles, Wand2 } from 'lucide-react'
import ImageUploader from './ImageUploader'

interface AmplifyPanelProps {
  onResult: (result: any) => void
  onLoading: (loading: boolean) => void
  loading: boolean
  onSaved?: () => void
  onImageUploaded?: (url: string) => void
}

const examples = [
  'promoción de perfumes 2x800 pesos',
  '2x1 en zapatos 500 pesos, oferta limitada',
  'descuento 30% en electrónica, solo hoy',
  'nueva colección de lujo, exclusivo',
]

export default function AmplifyPanel({ onResult, onLoading, loading, onSaved, onImageUploaded }: AmplifyPanelProps) {
  const [idea, setIdea] = useState('')
  const [style, setStyle] = useState('')
  const [saved, setSaved] = useState(false)
  const [uploadedImage, setUploadedImage] = useState<string | null>(null)

  async function handleAmplify() {
    if (!idea.trim()) return
    onLoading(true)
    setSaved(false)
    try {
      const res = await fetch('/api/amplify', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          idea, 
          style_override: style || undefined,
          save_campaign: true,
          campaign_name: idea.slice(0, 40),
          reference_image: uploadedImage
        }),
      })
      const data = await res.json()
      onResult(data)
      if (data.campaign_id) {
        setSaved(true)
        onSaved?.()
      }
    } catch (err) {
      console.error(err)
    } finally {
      onLoading(false)
    }
  }

  return (
    <div style={{
      background: 'rgba(15, 23, 42, 0.5)',
      border: '1px solid #1e293b',
      borderRadius: '12px',
      padding: '24px'
    }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '16px' }}>
        <div style={{
          width: '32px',
          height: '32px',
          borderRadius: '8px',
          background: 'rgba(139, 92, 246, 0.1)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center'
        }}>
          <Wand2 style={{ width: '16px', height: '16px', color: '#8b5cf6' }} />
        </div>
        <h2 style={{ fontSize: '14px', fontWeight: 600, color: 'white' }}>Prompt de Amplificación</h2>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
        <div>
          <label style={{ display: 'block', fontSize: '13px', fontWeight: 500, color: '#94a3b8', marginBottom: '6px' }}>
            Tu idea
          </label>
          <div style={{ position: 'relative' }}>
            <textarea
              id="idea-input"
              style={{
                width: '100%',
                padding: '12px 14px',
                background: 'rgba(2, 6, 23, 0.8)',
                border: '1px solid #1e293b',
                borderRadius: '8px',
                color: '#f8fafc',
                fontSize: '14px',
                lineHeight: 1.5,
                resize: 'none',
                minHeight: '80px'
              }}
              rows={3}
              placeholder="Ej: promoción de perfumes 2x800 pesos"
              value={idea}
              onChange={(e) => setIdea(e.target.value)}
              maxLength={500}
            />
            <span style={{
              position: 'absolute',
              bottom: '8px',
              right: '12px',
              fontSize: '11px',
              color: '#475569'
            }}>
              {idea.length}/500
            </span>
          </div>
        </div>

        <div>
          <label style={{ display: 'block', fontSize: '13px', fontWeight: 500, color: '#94a3b8', marginBottom: '6px' }}>
            Estilo
          </label>
          <select
            style={{
              width: '100%',
              padding: '10px 12px',
              background: 'rgba(2, 6, 23, 0.8)',
              border: '1px solid #1e293b',
              borderRadius: '8px',
              color: '#f8fafc',
              fontSize: '14px'
            }}
            value={style}
            onChange={(e) => setStyle(e.target.value)}
          >
            <option value="">Auto-detectar</option>
            <option value="lujo">Lujo</option>
            <option value="premium">Premium</option>
            <option value="elegante">Elegante</option>
            <option value="tendencia">Tendencia</option>
          </select>
        </div>

        <ImageUploader
          onImageUploaded={(url) => {
            setUploadedImage(url || null)
            onImageUploaded?.(url)
          }}
          uploadedImage={uploadedImage}
        />

        <button
          onClick={handleAmplify}
          disabled={loading || !idea.trim()}
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            gap: '8px',
            width: '100%',
            padding: '12px 20px',
            background: loading || !idea.trim() ? '#374151' : 'linear-gradient(135deg, #7c3aed, #6366f1)',
            color: 'white',
            border: 'none',
            borderRadius: '8px',
            fontSize: '14px',
            fontWeight: 500,
            cursor: loading || !idea.trim() ? 'not-allowed' : 'pointer',
            transition: 'all 0.15s ease',
            position: 'relative',
            overflow: 'hidden'
          }}
        >
          {loading ? (
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <div style={{
                width: '18px',
                height: '18px',
                border: '2px solid rgba(255,255,255,0.3)',
                borderTopColor: 'white',
                borderRadius: '50%',
                animation: 'spin 0.8s linear infinite'
              }} />
              <span>Amplificando...</span>
            </div>
          ) : (
            <>
              <Sparkles style={{ width: '16px', height: '16px' }} />
              <span>Amplificar Idea</span>
            </>
          )}
        </button>

        {saved && (
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '6px',
            padding: '8px 12px',
            borderRadius: '6px',
            background: 'rgba(16, 185, 129, 0.1)',
            border: '1px solid rgba(16, 185, 129, 0.2)'
          }}>
            <span style={{ fontSize: '12px', color: '#34d399' }}>✓ Guardada en historial</span>
          </div>
        )}
      </div>

      <div style={{ height: '1px', background: '#1e293b', margin: '20px 0' }} />

      <div>
        <p style={{ fontSize: '12px', color: '#475569', marginBottom: '8px' }}>Sugerencias rápidas</p>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
          {examples.map((ex, i) => (
            <button
              key={i}
              onClick={() => setIdea(ex)}
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '6px',
                padding: '6px 12px',
                background: 'rgba(30, 41, 59, 0.4)',
                border: '1px solid #1e293b',
                borderRadius: '6px',
                fontSize: '12px',
                color: '#94a3b8',
                cursor: 'pointer',
                transition: 'all 0.15s ease'
              }}
            >
              {ex.length > 24 ? ex.slice(0, 24) + '...' : ex}
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}
