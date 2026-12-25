const { InvalidInputError, NotFoundError, PaymentRefusedError, runStep } = require('../errors');
const { PAYMENT_STATUS } = require('../models/payment');

const COURSE_NOT_FOUND = 'Curso não encontrado';

class CheckoutController {
    constructor({ courses, users, purchases, paymentGateway, logger }) {
        this.courses = courses;
        this.users = users;
        this.purchases = purchases;
        this.paymentGateway = paymentGateway;
        this.logger = logger;
    }

    async checkout({ buyer, courseId, cardNumber }) {
        const course = await this.#findCourse(courseId);
        const isNewBuyer = !(await runStep('Erro DB', () => this.users.findByEmail(buyer.email)));

        // A senha só é usada para criar a conta. Em conta existente, ela é ignorada.
        if (isNewBuyer && buyer.password && typeof buyer.password !== 'string') {
            throw new InvalidInputError('Bad Request');
        }

        // O pagamento é decidido antes de qualquer gravação.
        const paymentStatus = await this.paymentGateway.charge({ cardNumber, amount: course.price });
        if (paymentStatus !== PAYMENT_STATUS.PAID) {
            this.logger.info('Pagamento recusado', { courseId: course.id });
            throw new PaymentRefusedError('Pagamento recusado');
        }

        const enrollmentId = await this.purchases.register({ buyer, isNewBuyer, course, paymentStatus });
        this.logger.info('Checkout concluído', { courseId: course.id, enrollmentId });
        return enrollmentId;
    }

    async #findCourse(courseId) {
        let course;
        try {
            course = await this.courses.findActive(courseId);
        } catch (cause) {
            // O contrato da API responde 404 também quando a consulta falha. A causa vai para o log.
            throw new NotFoundError(COURSE_NOT_FOUND, { cause });
        }
        if (!course) throw new NotFoundError(COURSE_NOT_FOUND);
        return course;
    }
}

module.exports = CheckoutController;
