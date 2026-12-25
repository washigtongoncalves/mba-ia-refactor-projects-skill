const { createHash, timingSafeEqual } = require('node:crypto');

const BEARER = /^Bearer +(\S+) *$/i;
const digest = (value) => createHash('sha256').update(value).digest();

// Compara os resumos, que têm sempre o mesmo tamanho, em tempo constante.
function hasValidToken(authorization, expectedToken) {
    const [, token] = BEARER.exec(authorization ?? '') ?? [];
    return Boolean(token && expectedToken) && timingSafeEqual(digest(token), digest(expectedToken));
}

function createRequireAdmin({ production, adminToken }) {
    return function requireAdmin(req, res, next) {
        if (!production || hasValidToken(req.get('Authorization'), adminToken)) return next();
        return res.status(403).send('Acesso negado');
    };
}

module.exports = createRequireAdmin;
