// Matrículas, pagamentos e auditoria usados no checkout. Escrevem sempre dentro de uma transação:
// recebem o executor `tx` entregue por db.runInTransaction (que vem da conexão injetada).
const createEnrollmentModel = () => ({
  create: async (tx, userId, courseId) =>
    (await tx.run('INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', [userId, courseId])).lastID,

  createPayment: (tx, enrollmentId, amount, status) =>
    tx.run('INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)', [enrollmentId, amount, status]),

  logAudit: (tx, action) =>
    tx.run("INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))", [action]),
});

module.exports = { createEnrollmentModel };
