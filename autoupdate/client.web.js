/**
 * Cliente de auto-actualización para navegador y React Native.
 * Misma semántica que client.js, pero sin dependencias de Node: usa Web Crypto.
 * Si la plataforma no expone crypto.subtle, NO se ofrece ninguna actualización.
 */
const API = 'https://api.github.com';

function subtle() {
  const c = globalThis.crypto;
  if (!c || !c.subtle) throw new Error('WebCrypto no disponible en esta plataforma');
  return c.subtle;
}

function hexBytes(hex, bytes, label) {
  if (typeof hex !== 'string' || !new RegExp(`^[0-9a-fA-F]{${bytes * 2}}$`).test(hex)) {
    throw new Error(`${label} inválido`);
  }
  return Uint8Array.from(hex.match(/../g).map((b) => parseInt(b, 16)));
}

/** Bytes crudos de la llave pública Ed25519 (32 bytes en hex). */
export function publicKeyBytesFromHex(hex) {
  return hexBytes(hex, 32, 'publicKeyHex');
}

/** Verifica SHA256SUMS con la firma Ed25519. Lanza si no coincide. */
export async function verifySums(sums, sigHex, publicKeyHex) {
  const key = await subtle().importKey(
    'raw', publicKeyBytesFromHex(publicKeyHex), { name: 'Ed25519' }, false, ['verify']
  );
  const sig = hexBytes(sigHex, 64, 'firma');
  const ok = await subtle().verify(
    'Ed25519', key, sig, new TextEncoder().encode(sums)
  );
  if (!ok) throw new Error('SHA256SUMS no firmado por esta app');
  return true;
}

async function fetchText(url, timeout = 15000, json = false) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeout);
  try {
    const r = await fetch(url, {
      headers: { Accept: 'application/vnd.github+json', 'User-Agent': 'jondvs-autoupdate' },
      signal: controller.signal,
    });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    return json ? await r.json() : await r.text();
  } finally {
    clearTimeout(timer);
  }
}

function expectedFromSums(sums, app) {
  const names = [app, `${app}.apk`];
  const line = sums.split('\n')
    .map((l) => l.trim().split(/\s+/))
    .find((p) => p.length >= 2 && names.includes(p[1].replace(/^\*/, '')));
  return line ? line[0] : null;
}

/**
 * Devuelve { version, url, expectedSha, notes, releaseUrl } o null si no hay update.
 * publicKeyHex es obligatorio: sin firma válida no se ofrece el release.
 */
export async function checkUpdate({ repo, app, current, publicKeyHex }) {
  if (!repo || !app || !publicKeyHex) throw new Error('repo, app y publicKeyHex requeridos');
  subtle(); // falla temprano si la plataforma no puede verificar firmas
  let release;
  try {
    release = await fetchText(`${API}/repos/${repo}/releases/latest`, 8000, true);
  } catch {
    const r = await fetch(`https://github.com/${repo}/releases/latest`, {
      redirect: 'manual', signal: (() => {
        const c = new AbortController();
        setTimeout(() => c.abort(), 8000);
        return c.signal;
      })(),
    });
    const tag = (r.headers.get('location') || '').split('/tag/')[1];
    if (!tag) return null;
    release = await fetchText(`${API}/repos/${repo}/releases/tags/${tag}`, 8000, true);
  }
  if (!release) return null;

  const assets = Object.fromEntries(
    (release.assets || []).map((a) => [a.name, a.browser_download_url])
  );
  // Política de seguridad: sin checksums firmados, el release no se ofrece.
  if (!assets['SHA256SUMS'] || !assets['SHA256SUMS.sig']) return null;

  let target = String(release.tag_name || '').replace(/^v/, '');
  if (assets['versions.json']) {
    try {
      const versions = JSON.parse(await fetchText(assets['versions.json']));
      target = versions[app] || target;
    } catch { /* versions.json inválido: usar tag */ }
  }
  if (!target || target === current) return null;

  const sums = await fetchText(assets['SHA256SUMS']);
  const sig = (await fetchText(assets['SHA256SUMS.sig'])).trim();
  await verifySums(sums, sig, publicKeyHex);

  const tag = String(release.tag_name || '').trim() || `v${target}`;
  return {
    version: target,
    url: assets[app] || assets[`${app}.apk`] || null,
    expectedSha: expectedFromSums(sums, app),
    notes: String(release.body || '').slice(0, 600),
    releaseUrl: `https://github.com/${repo}/releases/tag/${tag}`,
  };
}
