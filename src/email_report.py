"""
email_report.py
================
Sends email notifications/reports using Python's built-in `smtplib`
(no extra package needed). If SMTP isn't configured (no .env values set),
emails are simply skipped with a warning -- the rest of the app keeps working.

Two ready-made templates:
1. send_resume_report()  -> "Here's what we found in candidate X's resume"
2. send_weekly_summary() -> "Here are this week's analytics"
"""

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Dict, List

from src.config import SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, SMTP_FROM
from src.logger import logger


class EmailService:
    def __init__(self):
        self.host = SMTP_HOST
        self.port = SMTP_PORT
        self.user = SMTP_USER
        self.password = SMTP_PASSWORD
        self.from_email = SMTP_FROM or "noreply@talentscan.ai"

        # Only "enabled" if all required SMTP settings are present
        self.enabled = bool(self.host and self.user and self.password)

    def _send(self, to: List[str], subject: str, html_body: str) -> bool:
        """Low-level function that actually connects to the SMTP server and sends the message."""
        if not self.enabled:
            logger.warning("Email service is not configured (set SMTP_* values in .env) — skipping send.")
            return False

        msg = MIMEMultipart()
        msg["From"] = self.from_email
        msg["To"] = ", ".join(to)
        msg["Subject"] = subject
        msg.attach(MIMEText(html_body, "html"))

        try:
            with smtplib.SMTP(self.host, self.port) as server:
                server.starttls()
                server.login(self.user, self.password)
                server.send_message(msg)
            logger.info(f"Email sent to {', '.join(to)}: {subject}")
            return True
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False

    def send_resume_report(self, to: List[str], resume: Dict) -> bool:
        """Sends a nicely formatted summary of one parsed resume."""
        skills_html = "".join(f"<li>{s}</li>" for s in resume.get("skills", []))
        html = f"""
        <h2>Resume Report: {resume.get('name', 'Unknown')}</h2>
        <p><b>Email:</b> {resume.get('email', '')}</p>
        <p><b>Phone:</b> {resume.get('phone', '')}</p>
        <p><b>Skills:</b></p>
        <ul>{skills_html}</ul>
        """
        return self._send(to, f"Resume Report: {resume.get('name', 'Candidate')}", html)

    def send_weekly_summary(self, to: List[str], analytics: Dict) -> bool:
        """Sends a weekly digest using output from analytics.get_dashboard_metrics()."""
        skills_html = "".join(
            f"<li>{s['skill']} — {s['count']} resumes</li>" for s in analytics.get("top_skills", [])
        )
        html = f"""
        <h2>Weekly Resume Summary</h2>
        <p><b>Total resumes:</b> {analytics.get('total_resumes', 0)}</p>
        <p><b>Unique skills:</b> {analytics.get('total_unique_skills', 0)}</p>
        <p><b>Top skills:</b></p>
        <ul>{skills_html}</ul>
        """
        return self._send(to, "Weekly Resume Summary", html)


# A single shared instance used across the whole app
email_service = EmailService()
