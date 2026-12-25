# Optional notification integration point.
# Configure a real SMS gateway (e.g. a local provider) or SMTP credentials before sending messages.
from django.core.mail import send_mail
from django.conf import settings

def send_guardian_email(guardian, subject, message):
    if not guardian.email:
        return False
    send_mail(subject, message, getattr(settings, "DEFAULT_FROM_EMAIL", None), [guardian.email], fail_silently=False)
    return True

def send_guardian_sms(guardian, message):
    # Add your chosen Bangladesh SMS gateway API here.
    # Never store gateway API keys in source code; use environment variables.
    raise NotImplementedError("Connect an SMS gateway provider before enabling SMS delivery.")
