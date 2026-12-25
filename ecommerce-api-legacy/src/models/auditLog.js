class AuditLogModel {
    constructor(db) {
        this.db = db;
    }

    recordCheckout({ courseId, userId }, connection = this.db) {
        return connection.run(
            "INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))",
            [`Checkout curso ${courseId} por ${userId}`]
        );
    }
}

module.exports = AuditLogModel;
