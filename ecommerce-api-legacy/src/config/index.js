const DEFAULT_PORT = 3000;
const LOCAL_HOST = '127.0.0.1';
const IN_MEMORY_DATABASE = ':memory:';
const MODES = ['local', 'production'];

function parsePort(value) {
    if (!value) return DEFAULT_PORT;
    const port = Number(value);
    if (!Number.isInteger(port) || port < 0 || port > 65535) {
        throw new Error('PORT deve ser um número inteiro entre 0 e 65535');
    }
    return port;
}

// Único ponto do projeto que lê variáveis de ambiente.
function loadConfig(env = process.env) {
    const read = (name) => (env[name] ?? '').trim();
    const warnings = [];

    const requestedMode = read('APP_ENV').toLowerCase();
    const production = requestedMode === 'production';
    if (requestedMode && !MODES.includes(requestedMode)) {
        warnings.push(`APP_ENV não reconhecido. Valores aceitos: ${MODES.join(', ')}. Usando o modo local`);
    }

    const adminToken = read('ADMIN_TOKEN');
    if (production && !adminToken) {
        throw new Error('ADMIN_TOKEN é obrigatório quando APP_ENV=production');
    }
    if (!production) {
        warnings.push('Modo local: as rotas administrativas respondem sem credencial');
    }

    const requestedHost = read('HOST');
    if (!production && requestedHost && requestedHost !== LOCAL_HOST) {
        warnings.push(`HOST ignorado: o modo local escuta somente em ${LOCAL_HOST}`);
    }

    const databasePath = read('DATABASE_PATH') || IN_MEMORY_DATABASE;
    if (production && databasePath === IN_MEMORY_DATABASE) {
        warnings.push('Banco em memória: os dados somem ao reiniciar. Defina DATABASE_PATH para guardá-los');
    }

    return {
        production,
        adminToken,
        host: production && requestedHost ? requestedHost : LOCAL_HOST,
        port: parsePort(read('PORT')),
        databasePath,
        warnings,
    };
}

module.exports = { loadConfig };
