// O Express 4 não captura erros de funções assíncronas. Aqui eles seguem para o middleware de erros.
const asyncHandler = (handler) => (req, res, next) => handler(req, res).catch(next);

module.exports = asyncHandler;
