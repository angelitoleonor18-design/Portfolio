import smtplib
from email.message import EmailMessage

msg = EmailMessage()
msg['From'] = 'sender@example.test'
msg['To'] = 'you@domain.test'
msg['Subject'] = 'Direct SMTP Test'
msg.set_content('This is a direct test to the debug SMTP server.')

with smtplib.SMTP('127.0.0.1', 1025, timeout=10) as s:
    s.send_message(msg)

print('SENT')
