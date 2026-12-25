const { runStep } = require('../errors');

// Registra a compra inteira em uma transação: ou tudo é gravado, ou nada.
class PurchaseModel {
    constructor({ db, users, enrollments, payments, auditLogs, passwords }) {
        this.db = db;
        this.users = users;
        this.enrollments = enrollments;
        this.payments = payments;
        this.auditLogs = auditLogs;
        this.passwords = passwords;
    }

    async register({ buyer, isNewBuyer, course, paymentStatus }) {
        // O hash é lento de propósito. Calculá-lo antes evita segurar a fila do banco.
        const passwordHash = isNewBuyer ? await this.passwords.hash(buyer.password) : null;

        return runStep('Erro DB', () => this.db.transaction(async (connection) => {
            const userId = await this.#findOrCreateUser(buyer, passwordHash, connection);
            const enrollmentId = await runStep('Erro Matrícula', () => (
                this.enrollments.create({ userId, courseId: course.id }, connection)
            ));
            await runStep('Erro Pagamento', () => (
                this.payments.create({ enrollmentId, amount: course.price, status: paymentStatus }, connection)
            ));
            await this.auditLogs.recordCheckout({ courseId: course.id, userId }, connection);
            return enrollmentId;
        }));
    }

    // A busca é repetida dentro da transação porque outra requisição pode ter criado ou apagado o usuário.
    async #findOrCreateUser(buyer, passwordHash, connection) {
        const user = await this.users.findByEmail(buyer.email, connection);
        if (user) return user.id;

        return runStep('Erro ao criar usuário', async () => this.users.create({
            name: buyer.name,
            email: buyer.email,
            passwordHash: passwordHash ?? await this.passwords.hash(buyer.password),
        }, connection));
    }
}

module.exports = PurchaseModel;
