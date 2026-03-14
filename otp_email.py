import smtplib
import random
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


# OTP generate function
def generate_otp():

    otp = random.randint(100000, 999999)
    return otp



# Send OTP Email
def send_otp_email(receiver_email, otp):

    sender_email = "p.sindhu917645@gmail.com"
    sender_password = "xvfsfxxapanrcyaz"

    subject = "OTP Verification - Blockchain Voting System"

    body = f"""
Hello,

Your OTP for verification is:

{otp}

Do not share this OTP with anyone.

Thank You
Blockchain Voting System
"""

    message = MIMEMultipart()
    message["From"] = sender_email
    message["To"] = receiver_email
    message["Subject"] = subject

    message.attach(MIMEText(body, "plain"))

    try:

        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()

        server.login(sender_email, sender_password)

        text = message.as_string()

        server.sendmail(sender_email, receiver_email, text)

        server.quit()

        print("OTP Email Sent Successfully")

        return True

    except Exception as e:

        print("Error sending email:", e)

        return False