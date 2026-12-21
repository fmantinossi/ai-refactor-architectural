const config = require('../config');

const createReportController = ({ models }) => ({
  async financialReport(req, res) {
    const rows = await models.report.financialRows();
    const byCourse = new Map();
    for (const row of rows) {
      if (!byCourse.has(row.course_id)) {
        byCourse.set(row.course_id, { course: row.title, revenue: 0, students: [] });
      }
      if (row.enrollment_id === null) continue;
      const course = byCourse.get(row.course_id);
      if (row.status === config.paymentStatus.paid) course.revenue += row.amount;
      course.students.push({ student: row.student || 'Unknown', paid: row.amount || 0 });
    }
    res.json([...byCourse.values()]);
  },
});

module.exports = { createReportController };
