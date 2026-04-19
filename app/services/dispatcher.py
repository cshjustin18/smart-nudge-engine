import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.message import EmailMessage
from email.header import Header
from ..config import SMTP_HOST, SMTP_PORT, SMTP_USERNAME, SMTP_PASSWORD, SMTP_FROM


def send_push(device_token: str, title: str, body: str) -> str:
    if not device_token:
        raise ValueError("Missing push device token")
    print(f"[MOCK PUSH] token={device_token} | title={title} | body={body}")
    return "mock_push_message_id"


def send_line(line_user_id: str, body: str) -> str:
    if not line_user_id:
        raise ValueError("Missing LINE user id")
    print(f"[MOCK LINE] line_user_id={line_user_id} | body={body}")
    return "mock_line_message_id"



def _clean_text(value: str) -> str:
    if not value:
        return value
    return value.replace("\xa0", " ").strip()


def send_email(email: str, subject: str, body: str) -> str:
    if not email:
        raise ValueError("Missing email address")

    if not SMTP_USERNAME or not SMTP_PASSWORD:
        raise ValueError("SMTP credentials are not configured")

    clean_subject = _clean_text(subject)
    clean_body = _clean_text(body)

    print("SMTP_FROM repr =", repr(SMTP_FROM))
    print("SMTP_USERNAME repr =", repr(SMTP_USERNAME))
    print("recipient email repr =", repr(email))
    print("subject repr =", repr(clean_subject))
    print("body repr =", repr(clean_body))
    msg = EmailMessage()
    msg["From"] = SMTP_FROM
    msg["To"] = email
    msg["Subject"] = str(Header(clean_subject, "utf-8"))
    msg.set_content(clean_body, subtype="plain", charset="utf-8")


    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.starttls()
        server.login(SMTP_USERNAME, SMTP_PASSWORD)
        server.send_message(msg)

    return "smtp_email_sent"