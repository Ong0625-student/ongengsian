# email_utils.py (Gmail API 版本 - 支持用户名或完整邮箱)
import os, base64
import re
from email.mime.text import MIMEText
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.transport.requests import Request

# Gmail API 需要的权限范围
SCOPES = ["https://www.googleapis.com/auth/gmail.send"]

def get_gmail_service():
    """
    获取 Gmail 服务对象
    """
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("gmail_credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as token:
            token.write(creds.to_json())
    return build("gmail", "v1", credentials=creds)

def send_email(to_email: str, subject: str, html_body: str):
    """
    发送邮件
    to_email: 收件人邮箱，可以是完整邮箱，也可以只传用户名（会自动加 @gmail.com）
    subject: 邮件主题
    html_body: 邮件内容（HTML格式）
    """
    # 如果没有 @，就自动加上 @gmail.com
    if "@" not in to_email:
        to_email = f"{to_email}@gmail.com"

    # 验证邮箱格式
    if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", to_email):
        raise ValueError(f"Invalid email address: {to_email}")

    service = get_gmail_service()

    message = MIMEText(html_body, "html")
    message["to"] = to_email
    message["subject"] = subject
    message["from"] = "me"

    raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
    message_body = {"raw": raw_message}

    try:
        sent = service.users().messages().send(userId="me", body=message_body).execute()
        print(f"✅ Email sent to {to_email}, Message Id: {sent['id']}")
        return {"status": "sent", "id": sent["id"]}
    except Exception as e:
        print("❌ Error sending email:", e)
        return {"status": "error", "message": str(e)}

