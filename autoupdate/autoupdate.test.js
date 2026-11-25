import test from 'node:test';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import { verifySums as verifySumsNode, publicKeyFromHex } from './client.js';
import { verifySums, checkUpdate, publicKeyBytesFromHex } from './client.web.js';

const { publicKey, privateKey } = crypto.generateKeyPairSync('ed25519');
const pubHex = publicKey.export({ format: 'der', type: 'spki' }).subarray(-32).toString('hex');
const sign = (text) => crypto.sign(null, Buffer.from(text), privateKey).toString('hex');
const SUMS = 'abc123  demoapp.apk\n';

test('la llave pública hex es Ed25519 válida (cliente Node)', () => {
  assert.equal(publicKeyFromHex(pubHex).asymmetricKeyType, 'ed25519');
});

test('firma válida e inválida en client.js (Node)', () => {
  assert.equal(verifySumsNode(SUMS, sign(SUMS), pubHex), true);
  assert.throws(() => verifySumsNode(SUMS, '00'.repeat(64), pubHex), /no firmado/);
});

test('la llave pública hex se convierte a 32 bytes (WebCrypto)', () => {
  assert.equal(publicKeyBytesFromHex(pubHex).length, 32);
  assert.throws(() => publicKeyBytesFromHex('zz'), /inválido/);
});

test('firma válida en client.web.js (WebCrypto)', async () => {
  assert.equal(await verifySums(SUMS, sign(SUMS), pubHex), true);
});

test('firma inválida en client.web.js (WebCrypto)', async () => {
  await assert.rejects(verifySums(SUMS, '00'.repeat(64), pubHex), /no firmado/);
  await assert.rejects(verifySums(SUMS, sign(SUMS), '11'.repeat(32)));
});

test('checkUpdate sirve el release firmado y rechaza el manipulado', async () => {
  const sumsUrl = 'https://example.test/SHA256SUMS';
  const sigUrl = 'https://example.test/SHA256SUMS.sig';
  const apkUrl = 'https://example.test/demoapp.apk';
  const release = {
    tag_name: 'v1.2.3',
    body: 'Notas de la versión',
    assets: [
      { name: 'SHA256SUMS', browser_download_url: sumsUrl },
      { name: 'SHA256SUMS.sig', browser_download_url: sigUrl },
      { name: 'demoapp.apk', browser_download_url: apkUrl },
    ],
  };
  const texts = { [sumsUrl]: SUMS, [sigUrl]: sign(SUMS) };
  const originalFetch = globalThis.fetch;
  globalThis.fetch = async (url) => ({
    ok: true,
    status: 200,
    headers: { get: () => null },
    json: async () => release,
    text: async () => texts[url] ?? '',
  });
  const args = { repo: 'owner/repo', app: 'demoapp', current: '1.0.0', publicKeyHex: pubHex };
  try {
    const update = await checkUpdate(args);
    assert.deepEqual(update, {
      version: '1.2.3',
      url: apkUrl,
      expectedSha: 'abc123',
      notes: 'Notas de la versión',
      releaseUrl: 'https://github.com/owner/repo/releases/tag/v1.2.3',
    });
    texts[sigUrl] = '00'.repeat(64);
    await assert.rejects(checkUpdate(args), /no firmado/);
  } finally {
    globalThis.fetch = originalFetch;
  }
});
