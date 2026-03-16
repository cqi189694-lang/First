import smtplib
from email.mime.text import MIMEText
from email.header import Header

from config import settings


def send_email(subject: str, body: str, to_email: str) -> None:
    msg = MIMEText(body, "plain", "utf-8")
    msg["From"] = settings.SMTP_USER
    msg["To"] = to_email
    msg["Subject"] = Header(subject, "utf-8")

    if settings.SMTP_USE_SSL:
        server = smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10)
    else:
        server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10)
        server.starttls()

    try:
        server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.sendmail(settings.SMTP_USER, [to_email], msg.as_string())
    finally:
        server.quit()
