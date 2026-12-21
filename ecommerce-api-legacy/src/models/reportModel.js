// Model recebe a conexão por injeção (não importa o módulo de database).
const createReportModel = (db) => ({
  // Uma única query (sem N+1): cursos -> matrículas -> usuário -> pagamento.
  financialRows: () => db.all(`
    SELECT c.id AS course_id, c.title, e.id AS enrollment_id,
           u.name AS student, p.amount, p.status
    FROM courses c
    LEFT JOIN enrollments e ON e.course_id = c.id
    LEFT JOIN users u ON u.id = e.user_id
    LEFT JOIN payments p ON p.enrollment_id = e.id
    ORDER BY c.id, e.id`),
});

module.exports = { createReportModel };
