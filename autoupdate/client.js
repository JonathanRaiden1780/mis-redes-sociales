/**
 * Cliente de auto-actualización para las apps del usuario.
 * Patrón tv-remote: GitHub Releases + versions.json + SHA256SUMS firmado.
 * Sin dependencias externas (Node 18+ / navegador con fetch).
 */
import crypto from 'node:crypto';

const API = 'https://api.github.com';

async function getJson(url, timeout = 8000) {
  const r = await fetch(url, {
    headers: { Accept: 'application/vnd.github+json', 'User-Agent': 'jondvs-autoupdate' },
    signal: AbortSignal.timeout(timeout),
  });
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  return r.json();
}

async function getText(url, timeout = 15000) {
  const r = await fetch(url, { signal: AbortSignal.timeout(timeout) });
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  return r.text();
}

/** DER SPKI desde la llave pública cruda Ed25519 (32 bytes en hex). */
export function publicKeyFromHex(hex) {
  return crypto.createPublicKey({
    key: Buffer.from('302a300506032b6570032100' + hex, 'hex'),
    format: 'der', type: 'spki',
  });
}

/** Verifica SHA256SUMS con la firma Ed25519. Lanza si no coincide. */
export function verifySums(sums, sigHex, publicKeyHex) {
  const ok = crypto.verify(
    null, Buffer.from(sums), publicKeyFromHex(publicKeyHex), Buffer.from(sigHex, 'hex')
  );
  if (!ok) throw new Error('SHA256SUMS no firmado por esta app');
  return true;
}

export function sha256Hex(buffer) {
  return crypto.createHash('sha256').update(buffer).digest('hex');
}

function expectedFromSums(sums, app) {
  const line = sums.split('\n')
    .map((l) => l.trim().split(/\s+/))
    .find((p) => p.length >= 2 && p[1].replace(/^\*/, '') === app);
  return line ? line[0] : null;
}

/**
 * Devuelve { version, url, expectedSha, notes } o null cuando no hay update.
 * `publicKeyHex` es obligatorio para confiar en el release.
 */
export async function checkUpdate({ repo, app, current, publicKeyHex }) {
  if (!repo || !app || !publicKeyHex) throw new Error('repo, app y publicKeyHex requeridos');
  let release;
  try {
    release = await getJson(`${API}/repos/${repo}/releases/latest`);
  } catch (e) {
    // GitHub API limitado: la pagina de releases no cuenta contra el rate limit
    const r = await fetch(`https://github.com/${repo}/releases/latest`, {
      redirect: 'manual', signal: AbortSignal.timeout(8000),
    });
    const tag = (r.headers.get('location') || '').split('/tag/')[1];
    if (!tag) return null;
    release = await getJson(`${API}/repos/${repo}/releases/tags/${tag}`);
  }
  if (!release) return null;

  const assets = Object.fromEntries(
    (release.assets || []).map((a) => [a.name, a.browser_download_url])
  );
  // Sin checksums firmados, el release no se ofrece (politica de seguridad).
  if (!assets['SHA256SUMS'] || !assets['SHA256SUMS.sig']) return null;

  let target = String(release.tag_name || '').replace(/^v/, '');
  if (assets['versions.json']) {
    try {
      const versions = JSON.parse(await getText(assets['versions.json']));
      target = versions[app] || target;
    } catch { /* versions.json invalido: usar tag */ }
  }
  if (!target || target === current) return null;

  const sums = await getText(assets['SHA256SUMS']);
  const sig = (await getText(assets['SHA256SUMS.sig'])).trim();
  verifySums(sums, sig, publicKeyHex);

  return {
    version: target,
    url: assets[app] || assets[`${app}.apk`] || null,
    expectedSha: expectedFromSums(sums, app),
    notes: String(release.body || '').slice(0, 600),
  };
}

/** Descarga y verifica SHA-256 antes de escribir. */
export async function downloadVerified(update, dest, fs) {
  if (!update.url) throw new Error('sin URL de descarga');
  const r = await fetch(update.url, { signal: AbortSignal.timeout(120000) });
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  const buf = Buffer.from(await r.arrayBuffer());
  const got = sha256Hex(buf);
  if (update.expectedSha && got !== update.expectedSha) {
    throw new Error(`SHA-256 no coincide: ${got} != ${update.expectedSha}`);
  }
  await fs.promises.writeFile(dest, buf);
  return { bytes: buf.length, sha256: got };
}
