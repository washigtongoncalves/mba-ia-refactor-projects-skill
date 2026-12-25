class UserModel {
    constructor(db) {
        this.db = db;
    }

    findByEmail(email, connection = this.db) {
        return connection.get('SELECT id FROM users WHERE email = ?', [email]);
    }

    async create({ name, email, passwordHash }, connection = this.db) {
        const { lastId } = await connection.run(
            'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', [name, email, passwordHash]
        );
        return lastId;
    }

    // Apaga também matrículas e pagamentos, para não deixar registros órfãos.
    deleteWithHistory(id) {
        return this.db.transaction(async (connection) => {
            await connection.run(
                'DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)', [id]
            );
            await connection.run('DELETE FROM enrollments WHERE user_id = ?', [id]);
            await connection.run('DELETE FROM users WHERE id = ?', [id]);
        });
    }
}

module.exports = UserModel;
