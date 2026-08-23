import os
import resend


resend.api_key = os.getenv("RESEND_API_KEY")


def send_verification_email(
    email: str,
    verification_link: str
):
    params = {
        "from": os.getenv(
            "EMAIL_FROM",
            "onboarding@resend.dev"
        ),
        "to": [email],
        "subject": "Verify your email",
        "html": f"""
        <h2>Verify your email</h2>

        <p>
            Thank you for registering.
            Please click the button below to verify your email.
        </p>

        <a href="{verification_link}">
            Verify Email
        </a>

        <p>
            This link will expire in 15 minutes.
        </p>
        """
    }

    return resend.Emails.send(params)