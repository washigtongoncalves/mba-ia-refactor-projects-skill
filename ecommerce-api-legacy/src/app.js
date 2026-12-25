const express = require('express');
const { loadConfig } = require('./config');
const defaultLogger = require('./config/logger');
const Database = require('./database/connection');
const { createSchema } = require('./database/schema');
const { seedDatabase } = require('./database/seeds');
const UserModel = require('./models/user');
const CourseModel = require('./models/course');
const EnrollmentModel = require('./models/enrollment');
const { PaymentModel } = require('./models/payment');
const AuditLogModel = require('./models/auditLog');
const PurchaseModel = require('./models/purchase');
const FinancialReportModel = require('./models/financialReport');
const passwords = require('./models/password');
const SimulatedPaymentGateway = require('./services/simulatedPaymentGateway');
const CheckoutController = require('./controllers/checkoutController');
const ReportController = require('./controllers/reportController');
const UserController = require('./controllers/userController');
const checkoutRoutes = require('./routes/checkoutRoutes');
const reportRoutes = require('./routes/reportRoutes');
const userRoutes = require('./routes/userRoutes');
const createRequireAdmin = require('./middlewares/requireAdmin');
const createErrorHandler = require('./middlewares/errorHandler');

// Monta a aplicação: único lugar que conhece todas as dependências.
async function createApp({ config, logger = defaultLogger, paymentGateway = new SimulatedPaymentGateway() }) {
    const db = await Database.open(config.databasePath);
    const users = new UserModel(db);
    const courses = new CourseModel(db);
    const enrollments = new EnrollmentModel(db);
    const payments = new PaymentModel(db);
    const auditLogs = new AuditLogModel(db);
    const purchases = new PurchaseModel({ db, users, enrollments, payments, auditLogs, passwords });
    const financialReport = new FinancialReportModel(db);

    await createSchema(db);
    await seedDatabase({ db, users, enrollments, payments, passwords, includeDemoUser: !config.production });

    const requireAdmin = createRequireAdmin(config);
    const app = express();
    app.set('env', 'production'); // páginas de erro do Express sem stack trace, nos dois modos
    app.use(express.json());
    app.use(checkoutRoutes({
        controller: new CheckoutController({ courses, users, purchases, paymentGateway, logger }),
    }));
    app.use(reportRoutes({ controller: new ReportController({ financialReport }), requireAdmin }));
    app.use(userRoutes({ controller: new UserController({ users }), requireAdmin }));
    app.use(createErrorHandler({ logger }));
    return app;
}

async function start(logger = defaultLogger) {
    const config = loadConfig();
    config.warnings.forEach((warning) => logger.warn(warning));

    const app = await createApp({ config, logger });
    const server = app.listen(config.port, config.host, () => {
        const mode = config.production ? 'production' : 'local';
        logger.info(`LMS rodando em http://${config.host}:${server.address().port} (modo ${mode})`);
    });
    server.on('error', failToStart);
}

function failToStart(error) {
    defaultLogger.error(`A aplicação não iniciou: ${error.message}`);
    process.exit(1);
}

if (require.main === module) start().catch(failToStart);

module.exports = { createApp };
