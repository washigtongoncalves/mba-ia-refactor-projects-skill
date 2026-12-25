function write(output, level, message, details) {
    const line = `${new Date().toISOString()} [${level}] ${message}`;
    if (details === undefined) output(line);
    else output(line, details);
}

// Quem chama não deve passar senhas, tokens nem dados de cartão.
const logger = {
    info: (message, details) => write(console.log, 'INFO', message, details),
    warn: (message, details) => write(console.warn, 'WARN', message, details),
    error: (message, details) => write(console.error, 'ERROR', message, details),
};

module.exports = logger;
