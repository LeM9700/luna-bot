const { encrypt, decrypt } = require('./crypto');

describe('crypto (AES-256-GCM helper)', () => {
  const ORIGINAL_ENV = process.env;

  beforeEach(() => {
    process.env = { ...ORIGINAL_ENV, ENCRYPTION_KEY: 'a'.repeat(64) };
  });

  afterEach(() => {
    process.env = ORIGINAL_ENV;
  });

  it('decrypts exactly what it encrypted', () => {
    const plaintext = 'hello luna';
    const ciphertext = encrypt(plaintext);
    expect(decrypt(ciphertext)).toBe(plaintext);
  });

  it('produces a different ciphertext each time (random IV)', () => {
    const a = encrypt('same message');
    const b = encrypt('same message');
    expect(a).not.toBe(b);
  });
});
