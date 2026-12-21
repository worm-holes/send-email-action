import argparse
import smtplib
from email.message import EmailMessage
from email.parser import BytesParser
from email.policy import default
from email.utils import getaddresses


def bare_addresses(header_value: str):
    """Extract bare email addresses from a From/To/CC header value."""
    return [addr for _, addr in getaddresses([header_value]) if addr]


def send_email(
    smtp: str,
    email: str = "",
    to: str = "",
    subject: str = "",
    body: str = "",
    eml_path: str = "",
    smtp_server: str = "smtp.qq.com",
    smtp_port: int = 465,
):
    if eml_path:
        with open(eml_path, "rb") as f:
            msg = BytesParser(policy=default).parse(f)
        if not email:
            email = (bare_addresses(str(msg["From"])) or [None])[0]
        if not to:
            to = ", ".join(bare_addresses(str(msg["To"])))
    else:
        msg = EmailMessage()
        msg["From"] = email
        msg["To"] = to
        msg["Subject"] = subject
        msg.set_content(body)

    if not smtp or not email or not to:
        raise ValueError(
            "smtp password, sender (--email/from) and receiver (--to/to) are required"
        )
    if not eml_path and not (subject or body):
        raise ValueError("subject/body (or a pre-built --eml file) are required")

    recipients = []
    for addr in [email] + bare_addresses(to):
        if addr not in recipients:
            recipients.append(addr)

    try:
        with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
            server.login(email, smtp)
            server.sendmail(email, recipients, msg.as_string())

        print("邮件发送成功!")
        return

    except smtplib.SMTPResponseException as e:
        if e.smtp_code == -1:
            print("邮件发送成功!")
        else:
            print(f"邮件发送失败: {e}")

    except Exception as e:
        print(f"邮件系统故障: {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Auto send email")
    parser.add_argument("--smtp", default="", help="SMTP token")
    parser.add_argument(
        "--email", default="", help="Sender email (optional when using --eml)"
    )
    parser.add_argument(
        "--to", default="", help="Receiver email (optional when using --eml)"
    )
    parser.add_argument("--subject", default="", help="Email subject")
    parser.add_argument("--body", default="", help="Email body")
    parser.add_argument(
        "--body-file", default="", help="Read the email body from this file"
    )
    parser.add_argument(
        "--eml", default="", help="Send a pre-built .eml file instead of subject/body"
    )
    parser.add_argument("--smtp-server", default="smtp.qq.com", help="SMTP server host")
    parser.add_argument("--smtp-port", type=int, default=465, help="SMTP server port")
    args = parser.parse_args()

    body = args.body
    if args.body_file:
        with open(args.body_file, encoding="utf-8") as f:
            body = f.read()

    try:
        send_email(
            smtp=args.smtp,
            email=args.email,
            to=args.to,
            subject=args.subject,
            body=body,
            eml_path=args.eml,
            smtp_server=args.smtp_server,
            smtp_port=args.smtp_port,
        )
    except ValueError as e:
        parser.error(str(e))
