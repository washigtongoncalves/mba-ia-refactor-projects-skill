const { PAYMENT_STATUS } = require('./payment');

const UNKNOWN_STUDENT = 'Unknown';

const REPORT_QUERY = `
    SELECT c.id AS course_id, c.title,
           e.id AS enrollment_id,
           u.id AS user_id, u.name AS student,
           p.id AS payment_id, p.amount, p.status
    FROM courses c
    LEFT JOIN enrollments e ON e.course_id = c.id
    LEFT JOIN users u ON u.id = e.user_id
    LEFT JOIN payments p ON p.enrollment_id = e.id
    ORDER BY c.id, e.id
`;

// Recebe uma linha por matrícula, ou uma só para o curso sem alunos.
function summarizeByCourse(rows) {
    const courses = new Map();
    for (const row of rows) {
        if (!courses.has(row.course_id)) {
            courses.set(row.course_id, { course: row.title, revenue: 0, students: [] });
        }
        if (row.enrollment_id === null) continue;

        const summary = courses.get(row.course_id);
        if (row.status === PAYMENT_STATUS.PAID) summary.revenue += row.amount;
        summary.students.push({
            student: row.user_id === null ? UNKNOWN_STUDENT : row.student,
            paid: row.payment_id === null ? 0 : row.amount,
        });
    }
    return [...courses.values()];
}

class FinancialReportModel {
    constructor(db) {
        this.db = db;
    }

    async generate() {
        return summarizeByCourse(await this.db.all(REPORT_QUERY));
    }
}

module.exports = FinancialReportModel;
