const config = require('../config');
const passwordService = require('../services/passwordService');
const paymentService = require('../services/paymentService');
const cache = require('../services/cacheService');
const { ValidationError, AuthenticationError, NotFoundError } = require('../utils/errors');

// Dependências (conexão e models) injetadas pelo composition root.
// Payload mantido (usr, eml, pwd, c_id, card); nomes internos descritivos.
const createCheckoutController = ({ db, models }) => async function checkout(req, res) {
  const { course: courseModel, user: userModel, enrollment: enrollmentModel } = models;
  const { usr: userName, eml: email, pwd: password, c_id: courseId, card } = req.body || {};
  if (!userName || !email || !courseId || !card) throw new ValidationError('Bad Request');

  const course = await courseModel.findActiveById(courseId);
  if (!course) throw new NotFoundError('Curso não encontrado');

  const existingUser = await userModel.findByEmail(email);
  if (!existingUser && !password) throw new ValidationError('Senha é obrigatória para novo usuário');

  // Conta existente só é usada por quem sabe a senha dela (conferida antes de cobrar).
  if (existingUser && !(password && await passwordService.verifyPassword(password, existingUser.pass))) {
    throw new AuthenticationError('Credenciais inválidas');
  }

  const status = paymentService.charge(card, course.price);
  if (status === config.paymentStatus.denied) throw new ValidationError('Pagamento recusado');

  const passwordHash = existingUser ? null : await passwordService.hashPassword(password);

  // Usuário, matrícula, pagamento e auditoria: tudo ou nada.
  const { userId, enrollmentId } = await db.runInTransaction(async (tx) => {
    const id = existingUser ? existingUser.id : await userModel.create(userName, email, passwordHash, tx);
    const enrId = await enrollmentModel.create(tx, id, courseId);
    await enrollmentModel.createPayment(tx, enrId, course.price, status);
    await enrollmentModel.logAudit(tx, `Checkout curso ${courseId} por ${id}`);
    return { userId: id, enrollmentId: enrId };
  });

  cache.set(`last_checkout_${userId}`, course.title);
  res.status(200).json({ msg: 'Sucesso', enrollment_id: enrollmentId });
};

module.exports = { createCheckoutController };
