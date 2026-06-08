#!/usr/bin/env python3
"""Send newsletter email via Gmail SMTP (App Password auth).

No OAuth setup required. Uses three environment variables — set them as
GitHub Actions Secrets in your private energy-newsletter repo.

Required env vars:
    GMAIL_USER   — sender Gmail address     (e.g. you@gmail.com)
    GMAIL_PASS   — 16-char App Password     (https://myaccount.google.com/apppasswords)
    RECIPIENT    — recipient address         (can be the same as GMAIL_USER)

Usage:
    python send_email.py "<subject>" <html_file_path>
"""

import os
import smtplib
import sys
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587


def send_email(subject: str, html_body: str) -> None:
    user = os.environ.get("GMAIL_USER", "").strip()
    password = os.environ.get("GMAIL_PASS", "").strip()
    recipient = os.environ.get("RECIPIENT", user).strip()

    if not user or not password:
        sys.exit(
            "ERROR: GMAIL_USER and GMAIL_PASS environment variables must be set.\n"
            "Get an App Password at: https://myaccount.google.com/apppasswords\n"
            "Set them as GitHub Actions Secrets (Settings → Secrets and variables → Actions)."
        )

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = user
    msg["To"] = recipient
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.ehlo()
        server.starttls()
        server.login(user, password)
        server.sendmail(user, recipient, msg.as_bytes())

    print(f"SUCCESS: Email sent to {recipient}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: send_email.py <subject> <html_file_path>")

    subject = sys.argv[1]
    html_path = Path(sys.argv[2])

    if not html_path.exists():
        sys.exit(f"ERROR: HTML file not found: {html_path}")

    send_email(subject, html_path.read_text(encoding="utf-8"))
