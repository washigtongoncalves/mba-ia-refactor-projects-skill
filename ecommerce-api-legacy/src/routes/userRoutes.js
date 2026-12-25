const { Router } = require('express');
const asyncHandler = require('./asyncHandler');

function userRoutes({ controller, requireAdmin }) {
    const router = Router();

    router.delete('/api/users/:id', requireAdmin, asyncHandler(async (req, res) => {
        await controller.deleteUser(req.params.id);
        res.send('Usuário deletado com suas matrículas e pagamentos.');
    }));

    return router;
}

module.exports = userRoutes;
