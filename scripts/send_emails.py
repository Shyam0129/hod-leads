"""Validate and, only with explicit confirmation, send queued outreach email."""

from __future__ import annotations

import argparse
import random
import smtplib
import time
from email.message import EmailMessage
from email.utils import formataddr
from pathlib import Path

from outreach_lib import (
    ROOT,
    dated_audit,
    domain,
    email,
    env,
    load_env,
    parse_draft,
    read_csv,
    safe_repo_path,
    suppressed,
    utc_now,
    write_csv,
)

QUEUE = ROOT / "outreach" / "queue.csv"
TRACKER = ROOT / "data" / "tracker.csv"
SUPPRESSION = ROOT / "data" / "suppression.csv"

QUEUE_FIELDS = [
    "company", "domain", "contact_name", "contact_title", "to_email", "email_file",
    "touch", "status", "sent_at", "next_touch_at", "audit_file", "notes",
]
TRACKER_FIELDS = [
    "timestamp", "company", "domain", "contact_name", "to_email", "subject", "touch",
    "status", "from_email", "signal", "service_pitched", "audit_file", "source", "crm_synced",
]


def validate_row(row: dict[str, str], tracker: list[dict[str, str]], suppression: list[dict[str, str]]) -> tuple[list[str], dict[str, str]]:
    problems: list[str] = []
    prepared: dict[str, str] = {}
    required = ("company", "domain", "contact_name", "to_email", "email_file", "touch", "audit_file")
    for field in required:
        if not row.get(field, "").strip():
            problems.append(f"missing {field}")

    try:
        touch = int(row.get("touch", "0"))
    except ValueError:
        touch = 0
    if touch not in (1, 2, 3):
        problems.append("touch must be 1, 2, or 3")
    if row.get("status", "").strip().lower() != "pending":
        problems.append("status is not pending")

    to_email = email(row.get("to_email", ""))
    if to_email and ("@" not in to_email or " " in to_email):
        problems.append("invalid recipient address")
    if to_email and suppressed(to_email, suppression):
        problems.append("recipient is suppressed")

    try:
        draft_path = safe_repo_path(row.get("email_file", ""))
        audit_path = safe_repo_path(row.get("audit_file", ""))
        if not draft_path.is_file():
            problems.append("draft file does not exist")
        if not dated_audit(audit_path):
            problems.append("audit missing or has no dated evidence")
    except ValueError as exc:
        problems.append(str(exc))
        draft_path = Path()

    headers: dict[str, str] = {}
    if draft_path.is_file():
        try:
            headers, body = parse_draft(draft_path)
            if email(headers.get("TO", "")) != to_email:
                problems.append("draft TO does not match queue")
            if not headers.get("SUBJECT", ""):
                problems.append("draft has no subject")
            if headers.get("TOUCH", "") and headers["TOUCH"] != str(touch):
                problems.append("draft TOUCH does not match queue")
            if not body:
                problems.append("draft body is empty")
            if headers.get("SUBJECT", "").lower().startswith("re:"):
                problems.append("subject must not use a fake Re: prefix")
            if not headers.get("SUBJECT", "").isascii():
                problems.append("subject must be ASCII")
        except (OSError, ValueError) as exc:
            problems.append(f"invalid draft: {exc}")

    company = row.get("company", "").strip().lower()
    contact_rows = [r for r in tracker if r.get("company", "").strip().lower() == company]
    terminal = {"replied_positive", "replied_negative", "opted_out", "meeting_booked", "won", "lost"}
    if any(r.get("status", "").strip().lower() in terminal for r in contact_rows):
        problems.append("company has a terminal/reply event in tracker")
    unique_contacts = {email(r.get("to_email", "")) for r in contact_rows if r.get("to_email", "")}
    if to_email:
        unique_contacts.add(to_email)
    if len(unique_contacts) > 2:
        problems.append("company exceeds two-contact cap")
    this_contact = [r for r in contact_rows if email(r.get("to_email", "")) == to_email]
    sent_touches = {int(r["touch"]) for r in this_contact if r.get("touch", "").isdigit() and r.get("status", "").lower() == "sent"}
    if touch in sent_touches:
        problems.append("this touch is already tracked as sent")
    if touch > 1 and (touch - 1) not in sent_touches:
        problems.append(f"touch {touch} requires a sent touch {touch - 1}")
    if len(sent_touches) >= 3:
        problems.append("contact exceeds three-touch cap")

    prepared.update({"draft_path": str(draft_path), "subject": headers.get("SUBJECT", ""), "body": body if draft_path.is_file() else ""})
    return problems, prepared


def footer(values: dict[str, str]) -> str:
    address = env(values, "POSTAL_ADDRESS")
    unsubscribe = env(values, "UNSUBSCRIBE_URL")
    sender = env(values, "SENDER_NAME", "HOG Marketing")
    phone = env(values, "PHONE")
    phone_line = f"\n{phone} | hogmarketing.com" if phone else "\nhogmarketing.com"
    return (
        "--\n"
        f"{sender} | HOG Marketing\n"
        f"{address}{phone_line}\n\n"
        "You received this because your business appeared to be a fit for our services.\n"
        f"Don't want to hear from us again? Reply \"unsubscribe\" or click here: {unsubscribe}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--send", action="store_true", help="send mail; dry run is the default")
    parser.add_argument("--confirm", action="store_true", help="confirm the reviewed batch")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--delay-min", type=float, default=60)
    parser.add_argument("--delay-max", type=float, default=180)
    args = parser.parse_args()
    if args.limit < 1 or args.delay_min < 0 or args.delay_max < args.delay_min:
        parser.error("invalid limit or delay")

    values = load_env()
    queue = read_csv(QUEUE)
    tracker = read_csv(TRACKER)
    suppression = read_csv(SUPPRESSION)
    candidates = [row for row in queue if row.get("status", "").lower() == "pending"][:args.limit]
    if not candidates:
        print("No pending queue rows.")
        return 0

    approved: list[tuple[dict[str, str], dict[str, str]]] = []
    for row in candidates:
        problems, prepared = validate_row(row, tracker, suppression)
        label = f"{row.get('company', '?')} -> {row.get('to_email', '?')}"
        if problems:
            print(f"BLOCK {label} | {'; '.join(problems)}")
        else:
            print(f"DRY   {label} | {prepared['subject']} | touch {row.get('touch')} | audit OK")
            approved.append((row, prepared))

    if not args.send:
        print("Dry run complete. Re-run with --send --confirm only after human approval.")
        return 0
    if not args.confirm:
        print("BLOCK send: --confirm is required after reviewing the dry run.")
        return 2
    if not approved:
        print("Nothing eligible to send.")
        return 2

    from_email = email(env(values, "FROM_EMAIL"))
    primary_domain = domain(env(values, "PRIMARY_DOMAIN", "hogmarketing.com"))
    cold_domain = domain(env(values, "COLD_SEND_DOMAIN"))
    if not from_email or not env(values, "SMTP_PASSWORD"):
        print("BLOCK send: SMTP identity or password is not configured.")
        return 2
    if not env(values, "POSTAL_ADDRESS") or not env(values, "UNSUBSCRIBE_URL"):
        print("BLOCK send: POSTAL_ADDRESS and UNSUBSCRIBE_URL are required.")
        return 2
    if not cold_domain or cold_domain == primary_domain or domain(from_email) != cold_domain:
        print("BLOCK send: FROM_EMAIL must use a configured warmed COLD_SEND_DOMAIN.")
        return 2
    try:
        daily_limit = min(int(env(values, "DAILY_SEND_LIMIT", "15")), 60)
    except ValueError:
        print("BLOCK send: DAILY_SEND_LIMIT must be an integer.")
        return 2
    if len(approved) > daily_limit:
        approved = approved[:daily_limit]

    smtp_host = env(values, "SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(env(values, "SMTP_PORT", "587"))
    smtp_user = env(values, "SMTP_USER")
    reply_to = env(values, "REPLY_TO", from_email)
    sent_count = 0
    try:
        with smtplib.SMTP(smtp_host, smtp_port, timeout=30) as server:
            server.starttls()
            server.login(smtp_user, env(values, "SMTP_PASSWORD"))
            for row, prepared in approved:
                message = EmailMessage()
                message["From"] = formataddr((env(values, "SENDER_NAME", "HOG Marketing"), from_email))
                message["To"] = row["to_email"].strip()
                message["Reply-To"] = reply_to
                message["Subject"] = prepared["subject"]
                message.set_content(prepared["body"] + "\n\n" + footer(values))
                server.send_message(message)
                row["status"] = "sent"
                row["sent_at"] = utc_now()
                tracker.append({
                    "timestamp": row["sent_at"], "company": row.get("company", ""), "domain": row.get("domain", ""),
                    "contact_name": row.get("contact_name", ""), "to_email": row.get("to_email", ""),
                    "subject": prepared["subject"], "touch": row.get("touch", ""), "status": "sent",
                    "from_email": from_email, "signal": "", "service_pitched": "", "audit_file": row.get("audit_file", ""),
                    "source": "send_emails.py", "crm_synced": "no",
                })
                sent_count += 1
                if sent_count < len(approved):
                    time.sleep(random.uniform(args.delay_min, args.delay_max))
    except smtplib.SMTPAuthenticationError:
        print("SEND ERROR: SMTP authentication failed; batch stopped.")
        return 1
    except (OSError, smtplib.SMTPException) as exc:
        print(f"SEND ERROR: SMTP operation failed; batch stopped ({type(exc).__name__}).")
        return 1

    write_csv(QUEUE, queue, QUEUE_FIELDS)
    write_csv(TRACKER, tracker, TRACKER_FIELDS)
    print(f"Sent {sent_count} message(s) and updated queue/tracker.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
