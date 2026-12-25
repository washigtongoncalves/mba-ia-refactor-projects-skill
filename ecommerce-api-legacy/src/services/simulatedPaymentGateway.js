const { PAYMENT_STATUS } = require('../models/payment');

// Regra da simulação: cartões que começam com 4 são aprovados. Nenhuma cobrança real é feita.
const APPROVED_CARD_PREFIX = '4';

class SimulatedPaymentGateway {
    async charge({ cardNumber }) {
        return cardNumber.startsWith(APPROVED_CARD_PREFIX) ? PAYMENT_STATUS.PAID : PAYMENT_STATUS.DENIED;
    }
}

module.exports = SimulatedPaymentGateway;
