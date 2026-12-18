// Matrículas, pagamentos e auditoria usados no checkout; recebem o executor da transação.
const create = async (tx, userId, courseId) =>
  (await tx.run('INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', [userId, courseId])).lastID;

const createPayment = (tx, enrollmentId, amount, status) =>
  tx.run('INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)', [enrollmentId, amount, status]);

const logAudit = (tx, action) =>
  tx.run("INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))", [action]);

module.exports = { create, createPayment, logAudit };
