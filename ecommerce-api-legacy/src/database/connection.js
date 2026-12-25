const sqlite3 = require('sqlite3');

// Acesso direto à conexão do SQLite, com promises no lugar de callbacks.
class Connection {
    constructor(handle) {
        this.handle = handle;
    }

    run(sql, params = []) {
        return new Promise((resolve, reject) => {
            this.handle.run(sql, params, function onResult(error) {
                if (error) reject(error);
                else resolve({ lastId: this.lastID });
            });
        });
    }

    get(sql, params = []) {
        return new Promise((resolve, reject) => {
            this.handle.get(sql, params, (error, row) => (error ? reject(error) : resolve(row)));
        });
    }

    all(sql, params = []) {
        return new Promise((resolve, reject) => {
            this.handle.all(sql, params, (error, rows) => (error ? reject(error) : resolve(rows)));
        });
    }
}

// O banco em memória só existe em uma conexão, compartilhada por todas as requisições.
// A fila impede que uma operação entre no meio da transação de outra requisição.
class Database {
    #connection;
    #queue = Promise.resolve();

    constructor(connection) {
        this.#connection = connection;
    }

    static open(path) {
        return new Promise((resolve, reject) => {
            const handle = new sqlite3.Database(path, (error) => {
                if (error) reject(error);
                else resolve(new Database(new Connection(handle)));
            });
        });
    }

    run(sql, params) {
        return this.#enqueue(() => this.#connection.run(sql, params));
    }

    get(sql, params) {
        return this.#enqueue(() => this.#connection.get(sql, params));
    }

    all(sql, params) {
        return this.#enqueue(() => this.#connection.all(sql, params));
    }

    // Dentro de `work`, use somente a conexão recebida: a fila só anda quando a transação termina.
    transaction(work) {
        return this.#enqueue(async () => {
            await this.#connection.run('BEGIN IMMEDIATE');
            try {
                const result = await work(this.#connection);
                await this.#connection.run('COMMIT');
                return result;
            } catch (error) {
                await this.#rollback(error);
                throw error;
            }
        });
    }

    async #rollback(originalError) {
        try {
            await this.#connection.run('ROLLBACK');
        } catch (rollbackError) {
            // O SQLite pode já ter desfeito a transação sozinho. O erro original é o que importa.
            originalError.rollbackError = rollbackError;
        }
    }

    #enqueue(operation) {
        const result = this.#queue.then(operation);
        this.#queue = result.catch(() => {});
        return result;
    }
}

module.exports = Database;
