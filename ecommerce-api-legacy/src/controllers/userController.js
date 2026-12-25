const { runStep } = require('../errors');

class UserController {
    constructor({ users }) {
        this.users = users;
    }

    deleteUser(id) {
        return runStep('Erro DB', () => this.users.deleteWithHistory(id));
    }
}

module.exports = UserController;
