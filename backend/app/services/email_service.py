import asyncio
import resend

from app.config import settings


async def send_report_email(
    to_email: str,
    report_url: str,
    monthly_savings: float,
    annual_savings: float,
) -> bool:
    """Send the saved report link via Resend without blocking the event loop."""
    if not settings.resend_api_key or settings.resend_api_key.startswith("re_your_"):
        return False

    resend.api_key = settings.resend_api_key
    subject = f"Your LLM Cost Report: Save ${monthly_savings:,.0f}/mo (${annual_savings:,.0f}/yr)"
    html = f"""
    <div style="font-family: sans-serif; max-width: 560px; margin: 0 auto; color: #111827;">
      <h2>Your Meterline LLM Cost Optimization Report</h2>
      <p>We found <strong>${monthly_savings:,.2f}/month</strong> (<strong>${annual_savings:,.2f}/year</strong>) in potential savings across your workload.</p>
      <p style="margin: 24px 0;">
        <a href="{report_url}" style="background: #0f766e; color: #ffffff; padding: 12px 20px; text-decoration: none; border-radius: 6px; font-weight: 600;">
          View &amp; Share Your Report
        </a>
      </p>
      <p style="font-size: 13px; color: #6b7280;">
        Note: Your email and company name are stripped from the public report URL so it is safe to share.
      </p>
    </div>
    """

    try:
        await asyncio.to_thread(
            resend.Emails.send,
            {
                "from": settings.resend_from_email,
                "to": [to_email],
                "subject": subject,
                "html": html,
            },
        )
        return True
    except Exception:
        # Never fail report creation if email delivery has a transient error
        return False


async def send_price_alert_email(
    to_email: str,
    report_url: str,
    old_savings: float,
    new_savings: float,
) -> bool:
    """Notify user when provider price changes shift their monthly savings."""
    if not settings.resend_api_key or settings.resend_api_key.startswith("re_your_"):
        return False

    resend.api_key = settings.resend_api_key
    subject = f"LLM Price Update: Your potential savings changed to ${new_savings:,.0f}/mo"
    html = f"""
    <div style="font-family: sans-serif; max-width: 560px; margin: 0 auto; color: #111827;">
      <h2>Provider Prices Changed for Your LLM Stack</h2>
      <p>Your estimated monthly savings updated from <strong>${old_savings:,.2f}/mo</strong> to <strong>${new_savings:,.2f}/mo</strong>.</p>
      <p style="margin: 24px 0;">
        <a href="{report_url}" style="background: #0f766e; color: #ffffff; padding: 12px 20px; text-decoration: none; border-radius: 6px; font-weight: 600;">
          View Updated Report
        </a>
      </p>
    </div>
    """

    try:
        await asyncio.to_thread(
            resend.Emails.send,
            {
                "from": settings.resend_from_email,
                "to": [to_email],
                "subject": subject,
                "html": html,
            },
        )
        return True
    except Exception:
        return False
