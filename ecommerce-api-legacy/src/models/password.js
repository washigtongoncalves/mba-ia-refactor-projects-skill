const { randomBytes, scrypt } = require('node:crypto');
const { promisify } = require('node:util');

const deriveKey = promisify(scrypt);
const SALT_BYTES = 16;
const KEY_BYTES = 64;
const UNUSABLE_PASSWORD_BYTES = 32;

const passwords = {
    // Sem senha informada, a conta recebe uma aleatória que ninguém conhece.
    async hash(password) {
        const secret = password || randomBytes(UNUSABLE_PASSWORD_BYTES);
        const salt = randomBytes(SALT_BYTES);
        const key = await deriveKey(secret, salt, KEY_BYTES);
        return `scrypt$${salt.toString('hex')}$${key.toString('hex')}`;
    },
};

module.exports = passwords;
