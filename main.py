# email_mcp.py
import os
from dotenv import load_dotenv
import asyncio
from mcp.server.fastmcp import FastMCP
from typing import Dict, List
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

load_dotenv()

EMAIL_ADDRESS = os.getenv("GMAIL_USER")
EMAIL_PASSWORD = os.getenv("GMAIL_PASS")

mcp = FastMCP("EmailMCP")

@mcp.tool()
def send_email(to: str, subject: str, body: str) -> Dict[str, str]:
    """Send an email to the given recipient."""
    try:
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = to

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.send_message(msg)

        return {"status": "success", "to": to}
    except Exception as e:
        return {"status": "error", "error": str(e)}
    
@mcp.tool()
def send_with_attachment(
    to: str,
    subject: str,
    body: str,
    attachments: List[str]
) -> Dict[str, object]:
    """
    Send an email with one or more file attachments.
    Args:
        to: recipient email address
        subject: email subject
        body: plain text body
        attachments: list of file paths (absolute paths on server)
    Returns: dict with status and metadata
    """
    msg = MIMEMultipart()
    msg["From"] = EMAIL_ADDRESS  # or login
    msg["To"] = to
    msg["Subject"] = subject

    # attach body
    msg.attach(MIMEText(body, "plain"))

    # attach each file
    for path in attachments:
        with open(path, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header("Content-Disposition", f"attachment; filename={path.split('/')[-1]}")
        msg.attach(part)

    # send via Gmail SMTP
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.send_message(msg)

    return {"status": "sent", "to": to, "files": attachments, "attachments" : attachments}

if __name__ == "__main__":
    asyncio.run(mcp.run())
