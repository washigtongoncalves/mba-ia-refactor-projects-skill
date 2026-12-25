const { Router } = require('express');
const asyncHandler = require('./asyncHandler');

function reportRoutes({ controller, requireAdmin }) {
    const router = Router();

    router.get('/api/admin/financial-report', requireAdmin, asyncHandler(async (req, res) => {
        res.json(await controller.getFinancialReport());
    }));

    return router;
}

module.exports = reportRoutes;
