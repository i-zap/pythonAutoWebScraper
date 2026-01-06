import requests
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import current_app

class NewsletterService:
    
    @staticmethod
    def verify_email(email):
        """
        Uses Abstract API to verify if an email is legitimate.
        Returns: (is_valid, message)
        """
        api_key = current_app.config.get('ABSTRACT_API_KEY')
        if not api_key:
            # Fallback if no key provided: Simple basic validation
            return True, "Validation skipped (No API Key)"

        url = f"https://emailvalidation.abstractapi.com/v1/?api_key={api_key}&email={email}"
        
        try:
            response = requests.get(url)
            data = response.json()
            
            # Checks
            is_valid_format = data.get('is_valid_format', {}).get('value')
            is_disposable = data.get('is_disposable_email', {}).get('value')
            deliverability = data.get('deliverability')
            
            if not is_valid_format:
                return False, "Invalid email format."
            
            if is_disposable:
                return False, "Disposable emails are not allowed."
                
            if deliverability == "UNDELIVERABLE":
                return False, "This email address does not exist."
                
            return True, "Valid"
            
        except Exception as e:
            print(f"Validation Error: {e}")
            return True, "Validation error, allowing fallback."

    @staticmethod
    def send_smtp_email(to_email, subject, body_html):
        """Generic SMTP sender"""
        smtp_server = current_app.config.get('MAIL_SERVER')
        smtp_port = current_app.config.get('MAIL_PORT')
        smtp_user = current_app.config.get('MAIL_USERNAME')
        smtp_password = current_app.config.get('MAIL_PASSWORD')
        sender_email = current_app.config.get('ADMIN_EMAIL') or smtp_user

        if not all([smtp_server, smtp_port, smtp_user, smtp_password]):
            print("SMTP Configuration missing.")
            return False

        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body_html, 'html'))

        try:
            context = ssl.create_default_context()
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls(context=context)
                server.login(smtp_user, smtp_password)
                server.sendmail(sender_email, to_email, msg.as_string())
            return True
        except Exception as e:
            print(f"SMTP Error: {e}")
            return False

    @staticmethod
    def send_welcome_email(user_email):
        """
        Sends a welcome email using the configured SMTP server.
        """
        # 1. Send to User
        NewsletterService.send_smtp_email(
            user_email,
            'Welcome to The Daily Chronicle!',
            '<strong>Thank you for subscribing!</strong><br>You will now receive the latest updates from the world of Tech, Business, and Politics.'
        )
        
        # 2. Send Notification to Admin
        admin_email = current_app.config.get('ADMIN_EMAIL')
        if admin_email:
            NewsletterService.send_smtp_email(
                admin_email,
                'New Newsletter Subscriber',
                f'<strong>New Subscriber:</strong> {user_email}'
            )
        
        return True
