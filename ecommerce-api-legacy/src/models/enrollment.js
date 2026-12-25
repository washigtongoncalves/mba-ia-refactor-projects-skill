class EnrollmentModel {
    constructor(db) {
        this.db = db;
    }

    async create({ userId, courseId }, connection = this.db) {
        const { lastId } = await connection.run(
            'INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', [userId, courseId]
        );
        return lastId;
    }
}

module.exports = EnrollmentModel;
