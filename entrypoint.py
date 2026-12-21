import os
from sender import send_email


def input_value(name: str) -> str:
    return os.environ.get(f"INPUT_{name.upper()}", "").strip()


def main() -> None:
    body = input_value("body")
    body_file = input_value("body_file")
    if body_file:
        with open(body_file, encoding="utf-8") as f:
            body = f.read()

    try:
        send_email(
            smtp=input_value("smtp_password"),
            email=input_value("from"),
            to=input_value("to"),
            subject=input_value("subject"),
            body=body,
            eml_path=input_value("eml_path"),
            smtp_server=input_value("smtp_server") or "smtp.qq.com",
            smtp_port=int(input_value("smtp_port") or 465),
        )
    except ValueError as e:
        raise SystemExit(f"::error::{e}") from e


if __name__ == "__main__":
    main()
