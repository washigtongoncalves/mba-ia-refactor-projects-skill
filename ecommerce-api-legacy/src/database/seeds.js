const { PAYMENT_STATUS } = require('../models/payment');

const COURSES = [
    { title: 'Clean Architecture', price: 997.0 },
    { title: 'Docker', price: 497.0 },
];

// Usuário de demonstração, com senha conhecida. Só é criado no modo local.
const DEMO_USER = { name: 'Leonan', email: 'leonan@fullcycle.com.br', password: '123' };

async function insertCourses(connection) {
    const courses = [];
    for (const { title, price } of COURSES) {
        const { lastId } = await connection.run(
            'INSERT INTO courses (title, price, active) VALUES (?, ?, 1)', [title, price]
        );
        courses.push({ id: lastId, price });
    }
    return courses;
}

// Preenche somente um banco novo. Os cursos existem nos dois modos, porque não há rota para cadastrá-los.
async function seedDatabase({ db, users, enrollments, payments, passwords, includeDemoUser }) {
    const passwordHash = includeDemoUser ? await passwords.hash(DEMO_USER.password) : null;

    await db.transaction(async (connection) => {
        if (await connection.get('SELECT id FROM courses LIMIT 1')) return;

        const [course] = await insertCourses(connection);
        if (!includeDemoUser) return;

        const userId = await users.create({ ...DEMO_USER, passwordHash }, connection);
        const enrollmentId = await enrollments.create({ userId, courseId: course.id }, connection);
        await payments.create({ enrollmentId, amount: course.price, status: PAYMENT_STATUS.PAID }, connection);
    });
}

module.exports = { seedDatabase };
