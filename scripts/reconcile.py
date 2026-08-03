"""Apply reviewed inbox classifications to suppression and tracker files."""

from __future__ import annotations

import argparse

from outreach_lib import ROOT, domain, email, load_env, read_csv, suppressed, utc_now, write_csv

EVENTS = ROOT / "data" / "inbox_events.csv"
SUPPRESSION = ROOT / "data" / "suppression.csv"
TRACKER = ROOT / "data" / "tracker.csv"

SUPPRESSION_FIELDS = ["value", "scope", "reason", "added_at", "source"]
TRACKER_FIELDS = [
    "timestamp", "company", "domain", "contact_name", "to_email", "subject", "touch",
    "status", "from_email", "signal", "service_pitched", "audit_file", "source", "crm_synced",
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="write reviewed events to suppression/tracker")
    args = parser.parse_args()
    events = read_csv(EVENTS)
    if not events:
        print("No inbox events to reconcile.")
        return 0
    if not args.apply:
        print(f"{len(events)} inbox event(s) available. Review them, then re-run with --apply.")
        return 0

    suppression = read_csv(SUPPRESSION)
    tracker = read_csv(TRACKER)
    known_sources = {row.get("source", "") for row in suppression + tracker}
    added_suppression = 0
    added_tracker = 0
    for event in events:
        source = f"inbox:{event.get('message_id', '')}"
        if source in known_sources:
            continue
        sender = email(event.get("from_email", ""))
        classification = event.get("classification", "needs_review").strip().lower()
        if classification == "opted_out" and sender:
            value, scope, reason = domain(sender), "domain", "opt_out"
            if not suppressed(value, suppression):
                suppression.append({"value": value, "scope": scope, "reason": reason, "added_at": utc_now(), "source": source})
                added_suppression += 1
        elif classification == "bounce" and sender:
            value, scope, reason = sender, "email", "hard_bounce"
            if not suppressed(value, suppression):
                suppression.append({"value": value, "scope": scope, "reason": reason, "added_at": utc_now(), "source": source})
                added_suppression += 1

        tracker_status = {
            "replied_positive": "replied_positive",
            "replied_negative": "replied_negative",
            "wrong_person": "wrong_person",
            "bounce": "bounced",
            "opted_out": "opted_out",
        }.get(classification)
        if tracker_status:
            tracker.append({
                "timestamp": event.get("received_at", utc_now()), "company": "", "domain": domain(sender),
                "contact_name": "", "to_email": sender, "subject": event.get("subject", ""), "touch": "",
                "status": tracker_status, "from_email": env(load_env(), "IMAP_USER"), "signal": "",
                "service_pitched": "", "audit_file": "", "source": source, "crm_synced": "no",
            })
            added_tracker += 1
        known_sources.add(source)

    write_csv(SUPPRESSION, suppression, SUPPRESSION_FIELDS)
    write_csv(TRACKER, tracker, TRACKER_FIELDS)
    print(f"Applied {added_suppression} suppression record(s) and {added_tracker} tracker event(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
