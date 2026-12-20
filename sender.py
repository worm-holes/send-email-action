import smtplib
import argparse
from email.policy import default
from email.parser import BytesParser


def send_email(
    smtp: str,
    email: str,
    to: str,
    eml_path="./.github/crab.eml",
    smtp_server: str = "smtp.qq.com",
    smtp_port: int = 465,
):
    with open(eml_path, "rb") as f:
        msg = BytesParser(policy=default).parse(f)

    try:
        with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
            server.login(email, smtp)
            server.sendmail(email, [to, email], msg.as_string())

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
    parser.add_argument("--smtp", required=True, help="SMTP token")
    parser.add_argument("--email", required=True, help="Sender email")
    parser.add_argument("--to", required=True, help="Receiver email")
    args = parser.parse_args()
    send_email(args.smtp, args.email, args.to)
