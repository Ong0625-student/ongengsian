# test_email.py
from email_utils import send_email

send_email(
    "你的邮箱@gmail.com",   # 改成你自己的 Gmail
    "测试邮件 - Maintenance System",
    "<h1>这是一个测试</h1><p>来自自动化维护系统。</p>"
)


