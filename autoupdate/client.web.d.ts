export interface UpdateInfo {
  version: string;
  url: string | null;
  expectedSha: string | null;
  notes: string;
  releaseUrl: string;
}

export function publicKeyBytesFromHex(hex: string): Uint8Array;
export function verifySums(sums: string, sigHex: string, publicKeyHex: string): Promise<boolean>;
export function checkUpdate(args: {
  repo: string;
  app: string;
  current: string;
  publicKeyHex: string;
}): Promise<UpdateInfo | null>;
