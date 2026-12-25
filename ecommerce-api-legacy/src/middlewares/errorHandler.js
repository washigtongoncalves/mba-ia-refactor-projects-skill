const { STATUS_CODES } = require('node:http');
const {
    DomainError, InvalidInputError, PaymentRefusedError, NotFoundError, OperationFailedError,
} = require('../errors');

const STATUS_BY_ERROR = new Map([
    [InvalidInputError, 400],
    [PaymentRefusedError, 400],
    [NotFoundError, 404],
    [OperationFailedError, 500],
]);

// Erros do próprio Express, como JSON malformado, mantêm a página padrão. A mensagem original
// é descartada, porque pode conter caminhos internos e trechos do corpo, como o número do cartão.
function withoutDetails(error, req) {
    const cleanError = new Error(STATUS_CODES[error.status]);
    cleanError.status = error.status;
    cleanError.stack = `Requisição rejeitada: ${req.method} ${req.path} ${error.status} (${error.type ?? error.name})`;
    return cleanError;
}

function createErrorHandler({ logger }) {
    // O Express reconhece um middleware de erro pelos quatro parâmetros.
    return function errorHandler(error, req, res, next) {
        if (res.headersSent) return next(error);

        if (error instanceof DomainError) {
            if (error.cause) logger.error(`${req.method} ${req.path}: ${error.message}`, error.cause);
            return res.status(STATUS_BY_ERROR.get(error.constructor) ?? 500).send(error.message);
        }
        if (error.status >= 400 && error.status < 500) return next(withoutDetails(error, req));

        logger.error(`${req.method} ${req.path}: erro inesperado`, error);
        return res.status(500).send('Erro interno');
    };
}

module.exports = createErrorHandler;
