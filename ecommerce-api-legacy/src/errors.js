// Erros de negócio. A tradução para status HTTP fica no middleware de erros.
class DomainError extends Error {
    constructor(message, options) {
        super(message, options);
        this.name = this.constructor.name;
    }
}

class InvalidInputError extends DomainError {}
class PaymentRefusedError extends DomainError {}
class NotFoundError extends DomainError {}
class OperationFailedError extends DomainError {}

// Executa uma etapa e, se ela falhar, informa qual foi. A causa fica guardada para o log.
async function runStep(failureMessage, step) {
    try {
        return await step();
    } catch (cause) {
        if (cause instanceof DomainError) throw cause;
        throw new OperationFailedError(failureMessage, { cause });
    }
}

module.exports = {
    DomainError, InvalidInputError, PaymentRefusedError, NotFoundError, OperationFailedError, runStep,
};
