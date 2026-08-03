# HOG Marketing Lead Outreach

This repository is the initial implementation of the outreach operating playbook. It
uses Python's standard library and CSV files so the campaign remains inspectable and
portable while the workflow is validated.

## Current foundation

- Configuration placeholders for ICP, services, proof points, and disqualifiers.
- CSV schemas for leads, queue, tracker, suppression, and bounces.
- A dry-run-first sender with audit, suppression, tracker, touch, contact, and domain
  safety checks.
- Read-only inbox classification plus an explicit reconciliation step for replies,
  bounces, and opt-outs.
- Gmail SMTP/IMAP environment configuration kept out of git.

## Setup

1. Copy `.env.example` to `.env` and fill the compliance fields. The mailbox settings
   are already local-only; never commit `.env`.
2. Fill `config/proof-points.md` with only real, attributable claims.
3. Put a dated audit in `data/audits/` and a matching draft in
   `outreach/cold_emails/` before adding a queue row.
4. Review the queue with:

   ```powershell
   py -3 scripts/send_emails.py --limit 20
   ```

5. A real Gmail send requires the SMTP identity, app password, and explicit
   confirmation:

   ```powershell
   py -3 scripts/send_emails.py --send --confirm --limit 20
   ```

The sender appends a basic reply-based unsubscribe footer. Add a postal address and
unsubscribe URL to `.env` for campaign-compliant messages.

Inbox processing is similarly explicit:

```powershell
py -3 scripts/read_inbox.py --scan
py -3 scripts/reconcile.py
py -3 scripts/reconcile.py --apply
```

Review `data/inbox_events.csv` before using `--apply`.
