"""Notificações por e-mail. Sem SMTP configurado, apenas registra em log (nunca falha o fluxo)."""
import logging
import smtplib

from config.settings import Settings

logger = logging.getLogger(__name__)


class NotificationService:
    def __init__(self, settings=Settings):
        self._settings = settings

    def send_email(self, to, subject, body):
        if not self._settings.SMTP_HOST:
            logger.info("E-mail não enviado (SMTP não configurado): to=%s subject=%s", to, subject)
            return False
        try:
            with smtplib.SMTP(self._settings.SMTP_HOST, self._settings.SMTP_PORT, timeout=10) as server:
                server.starttls()
                server.login(self._settings.SMTP_USER, self._settings.SMTP_PASSWORD)
                server.sendmail(self._settings.SMTP_USER, to, f"Subject: {subject}\n\n{body}")
            logger.info("E-mail enviado para %s", to)
            return True
        except (smtplib.SMTPException, OSError):
            logger.exception("Erro ao enviar e-mail para %s", to)
            return False

    def notify_task_assigned(self, user, task):
        subject = f"Nova task atribuída: {task.title}"
        body = (f"Olá {user.name},\n\nA task '{task.title}' foi atribuída a você.\n\n"
                f"Prioridade: {task.priority}\nStatus: {task.status}")
        return self.send_email(user.email, subject, body)

    def notify_task_overdue(self, user, task):
        subject = f"Task atrasada: {task.title}"
        body = f"Olá {user.name},\n\nA task '{task.title}' está atrasada!\n\nData limite: {task.due_date}"
        return self.send_email(user.email, subject, body)


notification_service = NotificationService()
