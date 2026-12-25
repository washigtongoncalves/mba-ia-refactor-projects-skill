const { runStep } = require('../errors');

class ReportController {
    constructor({ financialReport }) {
        this.financialReport = financialReport;
    }

    getFinancialReport() {
        return runStep('Erro DB', () => this.financialReport.generate());
    }
}

module.exports = ReportController;
