# HOG Lead Outreach Agent Rules

- This is qualified B2B outreach, not bulk marketing.
- Never store credentials, API keys, or SMTP passwords in tracked files.
- Every draft must be backed by a dated, reproducible audit file.
- Only claims in `config/proof-points.md` may appear in an email.
- Check `data/suppression.csv` and `data/tracker.csv` before every queue write and send.
- Maximum two contacts per company and three touches per person.
- Any reply pauses the sequence; opt-outs suppress the whole domain when requested.
- The sender is dry-run by default. Real sends require explicit `--send --confirm`.
- Campaign sends should include a real postal address and unsubscribe mechanism when required by the recipient's jurisdiction.
- Never send to a row the human has not reviewed and approved.
