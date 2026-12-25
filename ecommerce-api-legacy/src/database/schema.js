// AUTOINCREMENT impede que um registro novo receba o id de um registro apagado.
const TABLES = [
    `CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT, pass TEXT
    )`,
    `CREATE TABLE IF NOT EXISTS courses (
        id INTEGER PRIMARY KEY, title TEXT, price REAL, active INTEGER
    )`,
    `CREATE TABLE IF NOT EXISTS enrollments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER REFERENCES users (id),
        course_id INTEGER REFERENCES courses (id)
    )`,
    `CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        enrollment_id INTEGER REFERENCES enrollments (id),
        amount REAL,
        status TEXT
    )`,
    `CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME
    )`,
];

async function createSchema(db) {
    // O SQLite só aplica as chaves estrangeiras quando isto é ligado em cada conexão.
    await db.run('PRAGMA foreign_keys = ON');
    for (const table of TABLES) await db.run(table);
}

module.exports = { createSchema };
