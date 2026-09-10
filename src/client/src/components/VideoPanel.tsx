/** Video panel for generating videos from scripts with AI enhancement. */

import { useState, useEffect } from 'react'
import { Video, Loader2, CheckCircle, AlertCircle, Play, Music, Sparkles } from 'lucide-react'

interface VideoTask {
  task_id: string
  state: string
  progress: number
  stage: string
  error: string
  result: {
    video_url: string
    video_path: string
    duration: number
    script: string
    ai_enhanced?: boolean
    ai_model?: string
    bgm_used?: boolean
  } | null
}

interface VideoPanelProps {
  script: string
  textOverlay?: string
  onVideoGenerated?: (videoUrl: string) => void
}

export default function VideoPanel({ script, textOverlay, onVideoGenerated }: VideoPanelProps) {
  const [generating, setGenerating] = useState(false)
  const [taskId, setTaskId] = useState<string | null>(null)
  const [task, setTask] = useState<VideoTask | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [enhanceScript, setEnhanceScript] = useState(true)
  const [bgmEnabled, setBgmEnabled] = useState(false)
  const [bgmPrompt, setBgmPrompt] = useState('upbeat summer pop')

  // Poll task status
  useEffect(() => {
    if (!taskId || task?.state === 'completed' || task?.state === 'failed') return

    const interval = setInterval(async () => {
      try {
        const res = await fetch(`/api/videos/status/${taskId}`)
        const data = await res.json()
        setTask(data)

        if (data.state === 'completed' && data.result?.video_url) {
          onVideoGenerated?.(data.result.video_url)
        }
      } catch (err) {
        console.error('Failed to poll task:', err)
      }
    }, 2000)

    return () => clearInterval(interval)
  }, [taskId, task?.state])

  async function handleGenerate() {
    if (!script.trim()) {
      setError('No hay script para generar el video')
      return
    }

    setGenerating(true)
    setError(null)
    setTask(null)

    try {
      const res = await fetch('/api/videos/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          topic: textOverlay || script.slice(0, 50),
          script: script,
          language: 'es',
          aspect_ratio: '9:16',
          generate_subtitles: true,
          use_amplifier: false,
          enhance_script: enhanceScript,
          script_tone: 'engaging',
          script_style: 'social_media',
          bgm_enabled: bgmEnabled,
          bgm_prompt: bgmPrompt,
        }),
      })

      const data = await res.json()
      if (data.task_id) {
        setTaskId(data.task_id)
      } else {
        setError(data.detail || 'Error al iniciar la generación')
      }
    } catch (err) {
      setError('Error de conexión')
    } finally {
      setGenerating(false)
    }
  }

  const isProcessing = task?.state === 'processing'
  const isCompleted = task?.state === 'completed'
  const isFailed = task?.state === 'failed'

  return (
    <div
      style={{
        background: 'rgba(15, 23, 42, 0.5)',
        border: '1px solid #1e293b',
        borderRadius: '12px',
        padding: '20px',
      }}
    >
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          marginBottom: '16px',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Video style={{ width: '16px', height: '16px', color: '#8b5cf6' }} />
          <h3 style={{ fontSize: '14px', fontWeight: 600, color: 'white' }}>
            Generar Video
          </h3>
        </div>
        {task && (
          <span
            style={{
              fontSize: '11px',
              padding: '2px 8px',
              borderRadius: '9999px',
              background: isCompleted
                ? 'rgba(16, 185, 129, 0.1)'
                : isFailed
                  ? 'rgba(239, 68, 68, 0.1)'
                  : 'rgba(139, 92, 246, 0.1)',
              color: isCompleted ? '#34d399' : isFailed ? '#f87171' : '#a78bfa',
            }}
          >
            {isCompleted ? 'Completado' : isFailed ? 'Error' : task.stage}
          </span>
        )}
      </div>

      {/* Script preview */}
      <div
        style={{
          background: 'rgba(0, 0, 0, 0.2)',
          borderRadius: '8px',
          padding: '12px',
          marginBottom: '16px',
          maxHeight: '80px',
          overflowY: 'auto',
        }}
      >
        <p style={{ fontSize: '12px', color: '#94a3b8', lineHeight: '1.4' }}>
          {script}
        </p>
      </div>

      {/* Options */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginBottom: '16px' }}>
        <label style={{ display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer' }}>
          <input
            type="checkbox"
            checked={enhanceScript}
            onChange={(e) => setEnhanceScript(e.target.checked)}
            style={{ accentColor: '#8b5cf6' }}
          />
          <Sparkles style={{ width: '14px', height: '14px', color: '#a78bfa' }} />
          <span style={{ fontSize: '12px', color: '#e2e8f0' }}>
            Mejorar guión con IA
          </span>
        </label>

        <label style={{ display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer' }}>
          <input
            type="checkbox"
            checked={bgmEnabled}
            onChange={(e) => setBgmEnabled(e.target.checked)}
            style={{ accentColor: '#8b5cf6' }}
          />
          <Music style={{ width: '14px', height: '14px', color: '#a78bfa' }} />
          <span style={{ fontSize: '12px', color: '#e2e8f0' }}>
            Añadir música de fondo
          </span>
        </label>

        {bgmEnabled && (
          <input
            type="text"
            value={bgmPrompt}
            onChange={(e) => setBgmPrompt(e.target.value)}
            placeholder="Estilo musical (ej: upbeat summer pop)"
            style={{
              padding: '6px 10px',
              borderRadius: '6px',
              border: '1px solid #1e293b',
              background: 'rgba(0, 0, 0, 0.2)',
              color: '#e2e8f0',
              fontSize: '12px',
            }}
          />
        )}
      </div>

      {/* Progress bar */}
      {(isProcessing || isCompleted) && (
        <div style={{ marginBottom: '16px' }}>
          <div
            style={{
              height: '4px',
              background: 'rgba(255, 255, 255, 0.05)',
              borderRadius: '2px',
              overflow: 'hidden',
            }}
          >
            <div
              style={{
                height: '100%',
                width: `${task?.progress || 0}%`,
                background: 'linear-gradient(90deg, #7c3aed, #6366f1)',
                borderRadius: '2px',
                transition: 'width 0.3s ease',
              }}
            />
          </div>
          <p style={{ fontSize: '11px', color: '#64748b', marginTop: '4px' }}>
            {task?.progress || 0}% - {task?.stage}
          </p>
        </div>
      )}

      {/* Error */}
      {error && (
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            padding: '8px 12px',
            background: 'rgba(239, 68, 68, 0.1)',
            border: '1px solid rgba(239, 68, 68, 0.2)',
            borderRadius: '6px',
            marginBottom: '16px',
          }}
        >
          <AlertCircle style={{ width: '14px', height: '14px', color: '#f87171' }} />
          <span style={{ fontSize: '12px', color: '#f87171' }}>{error}</span>
        </div>
      )}

      {/* Result */}
      {isCompleted && task?.result && (
        <div style={{ marginBottom: '16px' }}>
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              padding: '8px 12px',
              background: 'rgba(16, 185, 129, 0.1)',
              border: '1px solid rgba(16, 185, 129, 0.2)',
              borderRadius: '6px',
              marginBottom: '12px',
            }}
          >
            <CheckCircle style={{ width: '14px', height: '14px', color: '#34d399' }} />
            <span style={{ fontSize: '12px', color: '#34d399' }}>
              Video generado exitosamente
            </span>
          </div>

          {/* AI badge */}
          {task.result.ai_enhanced && (
            <div style={{ display: 'flex', gap: '8px', marginBottom: '8px' }}>
              <span
                style={{
                  fontSize: '10px',
                  padding: '2px 6px',
                  borderRadius: '4px',
                  background: 'rgba(139, 92, 246, 0.1)',
                  color: '#a78bfa',
                }}
              >
                ✨ IA: {task.result.ai_model}
              </span>
              {task.result.bgm_used && (
                <span
                  style={{
                    fontSize: '10px',
                    padding: '2px 6px',
                    borderRadius: '4px',
                    background: 'rgba(16, 185, 129, 0.1)',
                    color: '#34d399',
                  }}
                >
                  🎵 Con música
                </span>
              )}
            </div>
          )}

          {/* Video preview */}
          <div
            style={{
              background: 'rgba(0, 0, 0, 0.3)',
              borderRadius: '8px',
              overflow: 'hidden',
              aspectRatio: '9/16',
              maxHeight: '200px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <video
              src={task.result.video_url}
              controls
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'contain',
              }}
            />
          </div>
        </div>
      )}

      {/* Generate button */}
      <button
        onClick={handleGenerate}
        disabled={generating || isProcessing || !script.trim()}
        style={{
          width: '100%',
          padding: '10px 16px',
          borderRadius: '8px',
          fontSize: '13px',
          fontWeight: 500,
          color: 'white',
          background:
            generating || isProcessing
              ? 'rgba(139, 92, 246, 0.5)'
              : 'linear-gradient(135deg, #7c3aed, #6366f1)',
          border: 'none',
          cursor: generating || isProcessing ? 'not-allowed' : 'pointer',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: '8px',
          transition: 'all 0.15s ease',
        }}
      >
        {generating || isProcessing ? (
          <>
            <Loader2 style={{ width: '14px', height: '14px' }} className="animate-spin" />
            Generando...
          </>
        ) : (
          <>
            <Play style={{ width: '14px', height: '14px' }} />
            Generar Video
          </>
        )}
      </button>

      <p style={{ fontSize: '11px', color: '#64748b', marginTop: '8px', textAlign: 'center' }}>
        Audio TTS + subtítulos + IA opcional
      </p>
    </div>
  )
}
