import { useEffect, useState } from 'react'
import { checkForUpdate } from '../autoUpdate'

type UpdateInfo = NonNullable<Awaited<ReturnType<typeof checkForUpdate>>>

export default function AutoUpdateBanner() {
  const [update, setUpdate] = useState<UpdateInfo | null>(null)

  useEffect(() => {
    let alive = true
    checkForUpdate().then((found) => {
      if (alive) setUpdate(found)
    })
    return () => { alive = false }
  }, [])

  if (!update) return null

  return (
    <div role="status" style={{
      display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '16px',
      padding: '10px 24px', background: '#4c1d95', color: 'white', fontSize: '13px',
      borderBottom: '1px solid #6d28d9'
    }}>
      <span>Nueva versión disponible: v{update.version}</span>
      <a href={update.releaseUrl} target="_blank" rel="noopener noreferrer"
        style={{ color: 'white', fontWeight: 600, textDecoration: 'underline' }}>
        Ver release
      </a>
    </div>
  )
}
