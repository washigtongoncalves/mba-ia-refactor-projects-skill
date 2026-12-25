const PAYMENT_STATUS = Object.freeze({ PAID: 'PAID', DENIED: 'DENIED' });

class PaymentModel {
    constructor(db) {
        this.db = db;
    }

    create({ enrollmentId, amount, status }, connection = this.db) {
        return connection.run(
            'INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)', [enrollmentId, amount, status]
        );
    }
}

module.exports = { PaymentModel, PAYMENT_STATUS };
