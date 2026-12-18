const config = require('../config');
const database = require('../database');
const courseModel = require('../models/courseModel');
const userModel = require('../models/userModel');
const enrollmentModel = require('../models/enrollmentModel');
const passwordService = require('../services/passwordService');
const paymentService = require('../services/paymentService');
const cache = require('../services/cacheService');
const { ValidationError, NotFoundError } = require('../utils/errors');

// Payload mantido (usr, eml, pwd, c_id, card); nomes internos descritivos.
async function checkout(req, res) {
  const { usr: userName, eml: email, pwd: password, c_id: courseId, card } = req.body || {};
  if (!userName || !email || !courseId || !card) throw new ValidationError('Bad Request');

  const course = await courseModel.findActiveById(courseId);
  if (!course) throw new NotFoundError('Curso não encontrado');

  const existingUser = await userModel.findByEmail(email);
  if (!existingUser && !password) throw new ValidationError('Senha é obrigatória para novo usuário');

  const status = paymentService.charge(card, course.price);
  if (status === config.paymentStatus.denied) throw new ValidationError('Pagamento recusado');

  const passwordHash = existingUser ? null : await passwordService.hashPassword(password);

  // Usuário, matrícula, pagamento e auditoria: tudo ou nada.
  const { userId, enrollmentId } = await database.runInTransaction(async (tx) => {
    const id = existingUser ? existingUser.id : await userModel.create(userName, email, passwordHash, tx);
    const enrId = await enrollmentModel.create(tx, id, courseId);
    await enrollmentModel.createPayment(tx, enrId, course.price, status);
    await enrollmentModel.logAudit(tx, `Checkout curso ${courseId} por ${id}`);
    return { userId: id, enrollmentId: enrId };
  });

  cache.set(`last_checkout_${userId}`, course.title);
  res.status(200).json({ msg: 'Sucesso', enrollment_id: enrollmentId });
}

module.exports = { checkout };
