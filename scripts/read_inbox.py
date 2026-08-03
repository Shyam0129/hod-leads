"""Read Gmail inbox metadata and classify messages without sending or deleting mail."""

from __future__ import annotations

import argparse
import email as email_parser
import imaplib
from email.header import decode_header
from email.utils import parseaddr

from outreach_lib import ROOT, env, load_env, read_csv, utc_now, write_csv

EVENTS = ROOT / "data" / "inbox_events.csv"
FIELDS = ["message_id", "received_at", "from_email", "subject", "classification", "reason"]


def decode(value: str) -> str:
    parts: list[str] = []
    for chunk, charset in decode_header(value or ""):
        if isinstance(chunk, bytes):
            parts.append(chunk.decode(charset or "utf-8", errors="replace"))
        else:
            parts.append(chunk)
    return "".join(parts).strip()


def message_text(message: email_parser.message.Message) -> str:
    chunks: list[str] = []
    for part in message.walk() if message.is_multipart() else [message]:
        if part.get_content_type() != "text/plain":
            continue
        payload = part.get_payload(decode=True)
        if isinstance(payload, bytes):
            chunks.append(payload.decode(part.get_content_charset() or "utf-8", errors="replace"))
    return "\n".join(chunks)


def classify(subject: str, body: str) -> tuple[str, str]:
    text = f"{subject}\n{body}".lower()
    if any(term in text for term in ("unsubscribe", "remove me", "take me off", "stop emailing", "do not contact")):
        return "opted_out", "opt-out language detected"
    if any(term in text for term in ("delivery status notification", "mail delivery failed", "undeliverable", "returned mail")):
        return "bounce", "delivery-failure language detected"
    if any(term in text for term in ("interested", "send the audit", "let's talk", "lets talk", "book a call")):
        return "replied_positive", "positive-intent language detected"
    if any(term in text for term in ("not interested", "no thanks", "already have an agency")):
        return "replied_negative", "negative-intent language detected"
    if any(term in text for term in ("wrong person", "not responsible", "contact our marketing")):
        return "wrong_person", "routing language detected"
    return "needs_review", "no high-confidence rule matched"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scan", action="store_true", help="connect and read unseen message headers/bodies")
    parser.add_argument("--limit", type=int, default=100)
    args = parser.parse_args()
    if not args.scan:
        print("Inbox scan is read-only and disabled by default. Re-run with --scan to connect.")
        return 0
    values = load_env()
    user = env(values, "IMAP_USER")
    password = env(values, "IMAP_PASSWORD")
    if not user or not password:
        print("BLOCK inbox scan: IMAP_USER and IMAP_PASSWORD are not configured.")
        return 2

    existing = read_csv(EVENTS)
    known_ids = {row.get("message_id", "") for row in existing}
    events = existing[:]
    host = env(values, "IMAP_HOST", "imap.gmail.com")
    port = int(env(values, "IMAP_PORT", "993"))
    with imaplib.IMAP4_SSL(host, port) as mailbox:
        mailbox.login(user, password)
        mailbox.select("INBOX", readonly=True)
        status, data = mailbox.search(None, "UNSEEN")
        if status != "OK":
            print("Inbox search failed.")
            return 1
        message_numbers = data[0].split()[-args.limit:]
        for number in message_numbers:
            status, fetched = mailbox.fetch(number, "(RFC822)")
            if status != "OK":
                continue
            raw = next((part[1] for part in fetched if isinstance(part, tuple)), None)
            if not isinstance(raw, bytes):
                continue
            message = email_parser.message_from_bytes(raw)
            message_id = message.get("Message-ID", "").strip() or f"imap:{number.decode(errors='replace')}"
            if message_id in known_ids:
                continue
            subject = decode(message.get("Subject", ""))
            sender = parseaddr(message.get("From", ""))[1].strip().lower()
            classification, reason = classify(subject, message_text(message))
            events.append({
                "message_id": message_id, "received_at": utc_now(), "from_email": sender,
                "subject": subject, "classification": classification, "reason": reason,
            })
            known_ids.add(message_id)
        mailbox.logout()
    write_csv(EVENTS, events, FIELDS)
    print(f"Recorded {len(events) - len(existing)} new inbox event(s). Review before reconciliation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
