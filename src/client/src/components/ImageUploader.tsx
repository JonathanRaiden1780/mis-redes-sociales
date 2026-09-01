import { useState, useRef } from 'react'
import { Upload, X, Loader2, Check } from 'lucide-react'

interface ImageUploaderProps {
  onImageUploaded: (imageUrl: string) => void
  uploadedImage: string | null
}

export default function ImageUploader({ onImageUploaded, uploadedImage }: ImageUploaderProps) {
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  async function handleFileSelect(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0]
    if (!file) return

    setError(null)
    setSuccess(false)
    setUploading(true)

    try {
      const formData = new FormData()
      formData.append('file', file)

      const res = await fetch('/api/upload/image', {
        method: 'POST',
        body: formData,
      })

      const data = await res.json()
      
      if (data.success) {
        onImageUploaded(data.url)
        setSuccess(true)
        setTimeout(() => setSuccess(false), 3000)
      } else {
        setError(data.detail || 'Error al subir imagen')
      }
    } catch (err) {
      setError('Error de conexión')
    } finally {
      setUploading(false)
    }
  }

  function handleRemoveImage() {
    onImageUploaded('')
    setSuccess(false)
    setError(null)
  }

  return (
    <div style={{ marginBottom: '16px' }}>
      <p style={{ fontSize: '12px', fontWeight: 500, color: '#94a3b8', marginBottom: '8px' }}>
        Imagen del Producto (opcional)
      </p>
      
      {uploadedImage ? (
        <div style={{
          position: 'relative',
          borderRadius: '8px',
          overflow: 'hidden',
          border: success ? '2px solid #10b981' : '1px solid #1e293b',
          background: 'rgba(15, 23, 42, 0.5)',
          transition: 'border-color 0.3s'
        }}>
          <img
            src={`http://localhost:8000${uploadedImage}`}
            alt="Producto"
            style={{
              width: '100%',
              height: '120px',
              objectFit: 'contain',
              display: 'block'
            }}
          />
          {success && (
            <div style={{
              position: 'absolute',
              top: 0,
              left: 0,
              right: 0,
              bottom: 0,
              background: 'rgba(16, 185, 129, 0.2)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}>
              <div style={{
                background: '#10b981',
                borderRadius: '50%',
                width: '40px',
                height: '40px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center'
              }}>
                <Check style={{ width: '24px', height: '24px', color: 'white' }} />
              </div>
            </div>
          )}
          <button
            onClick={handleRemoveImage}
            style={{
              position: 'absolute',
              top: '8px',
              right: '8px',
              width: '24px',
              height: '24px',
              borderRadius: '50%',
              border: 'none',
              background: 'rgba(239, 68, 68, 0.9)',
              color: 'white',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}
          >
            <X style={{ width: '14px', height: '14px' }} />
          </button>
        </div>
      ) : (
        <div
          onClick={() => fileInputRef.current?.click()}
          style={{
            border: error ? '2px solid #ef4444' : success ? '2px solid #10b981' : '2px dashed #1e293b',
            borderRadius: '8px',
            padding: '20px',
            textAlign: 'center',
            cursor: uploading ? 'not-allowed' : 'pointer',
            opacity: uploading ? 0.7 : 1,
            transition: 'border-color 0.2s'
          }}
          onMouseEnter={(e) => { if (!uploading) e.currentTarget.style.borderColor = '#8b5cf6' }}
          onMouseLeave={(e) => { if (!uploading) e.currentTarget.style.borderColor = '#1e293b' }}
        >
          {uploading ? (
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '8px' }}>
              <Loader2 style={{ width: '24px', height: '24px', color: '#8b5cf6' }} className="animate-spin" />
              <p style={{ fontSize: '12px', color: '#64748b' }}>Subiendo imagen...</p>
            </div>
          ) : (
            <>
              <Upload style={{ width: '24px', height: '24px', color: success ? '#10b981' : '#475569', margin: '0 auto 8px' }} />
              <p style={{ fontSize: '12px', color: '#64748b' }}>
                {success ? '¡Imagen cargada con éxito!' : 'Click para subir imagen del producto'}
              </p>
              <p style={{ fontSize: '10px', color: '#475569', marginTop: '4px' }}>
                JPG, PNG, WEBP (máx. 10MB)
              </p>
            </>
          )}
        </div>
      )}

      <input
        ref={fileInputRef}
        type="file"
        accept="image/*"
        onChange={handleFileSelect}
        style={{ display: 'none' }}
      />

      {error && (
        <p style={{ fontSize: '11px', color: '#ef4444', marginTop: '8px' }}>{error}</p>
      )}
    </div>
  )
}