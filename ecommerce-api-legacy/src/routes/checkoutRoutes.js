const { Router } = require('express');
const { InvalidInputError } = require('../errors');
const asyncHandler = require('./asyncHandler');

const isFilledText = (value) => typeof value === 'string' && value.trim() !== '';
const isFilledTextOrNumber = (value) => isFilledText(value) || (typeof value === 'number' && value !== 0);

// Traduz os campos da API para os nomes usados no código.
function parseCheckout(body) {
    const { usr: name, eml: email, pwd: password, c_id: courseId, card: cardNumber } = body ?? {};
    const isValid = [name, email, courseId].every(isFilledTextOrNumber) && isFilledText(cardNumber);
    if (!isValid) throw new InvalidInputError('Bad Request');
    return { buyer: { name, email, password }, courseId, cardNumber };
}

function checkoutRoutes({ controller }) {
    const router = Router();

    router.post('/api/checkout', asyncHandler(async (req, res) => {
        const enrollmentId = await controller.checkout(parseCheckout(req.body));
        res.status(200).json({ msg: 'Sucesso', enrollment_id: enrollmentId });
    }));

    return router;
}

module.exports = checkoutRoutes;
