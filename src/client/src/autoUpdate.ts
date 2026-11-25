import { checkUpdate } from '../../../autoupdate/client.web.js'

export const AUTOUPDATE = {
  repo: 'JonathanRaiden1780/mis-redes-sociales',
  app: 'mis-redes-sociales',
  current: '0.1.0',
  publicKeyHex: 'a44978a7cfd0d2cc0463a08caade17a72d8372a9d10adf483dc0b9d820451a0b',
} as const

/** Devuelve la actualización firmada, o null si no hay release o falla la verificación. */
export async function checkForUpdate() {
  try {
    return await checkUpdate(AUTOUPDATE)
  } catch {
    return null
  }
}
