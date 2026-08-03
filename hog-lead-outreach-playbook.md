# HOG Marketing - Lead Outreach Operating Playbook

This playbook explains how to set up an end-to-end B2B lead-generation outreach system
with Codex: qualify target businesses, run an automated technical/marketing audit to
find a real hook, identify the right decision-maker, write a personalized cold email,
send it compliantly, track every action, handle bounces and opt-outs, and hand warm
replies to the sales team.

The goal is not to "blast" businesses. The goal is to run a disciplined pipeline:
find companies with a problem we can actually fix, prove we noticed it, make one clean
offer, and keep an audit trail that survives a legal complaint.

## 1. What This System Does

The operating system has nine parts:

1. Build a target list from defined ICP criteria.
2. Enrich and qualify each company against a fit score.
3. Run an automated audit of the prospect's web properties to find a real signal.
4. Find the decision-maker who owns the number that signal affects.
5. Draft a concise, signal-specific cold email.
6. Queue each email in a CSV with status tracking.
7. Send through a warmed secondary domain with compliant footers.
8. Read bounces and opt-outs, and reconcile both into suppression.
9. Route replies into the CRM as real pipeline.

Use Codex for the research, auditing, writing, verification, and file operations. Use
the human for final consent, credentials, pricing claims, and judgment calls.

## 2. Legal and Responsible-Use Rules

This is commercial email. It is regulated. Read this section twice.

**Hard legal requirements (US CAN-SPAM):**

- Accurate `From`, `Reply-To`, and routing information. No spoofing.
- Subject lines must not be deceptive.
- A valid physical postal address in every message.
- A clear, functioning opt-out mechanism.
- Opt-outs honored within 10 business days. **We honor within 24 hours.**

**If contacting the UK/EU (GDPR + PECR):** cold B2B email to a *corporate* subscriber
at a named business address is generally permissible under legitimate interests, but:

- You must identify yourself and your purpose.
- You must offer opt-out on every message.
- You must be able to produce, on request, a record of where the contact data came from
  and your legitimate-interests assessment.
- Sole traders and most partnerships are treated closer to individuals - higher bar.
- Do not email personal addresses (`@gmail.com` etc.) as a business contact.

**If contacting Canada (CASL):** materially stricter - implied consent generally requires
a published business address relevant to the recipient's role, plus disclosure. Get
counsel before running Canadian volume.

**House rules on top of the law:**

- Never fabricate a finding, a metric, a client name, or a case study number.
- Never claim an existing relationship that does not exist.
- Never scrape behind a login, bypass rate limits, or ignore `robots.txt`.
- Never buy scraped contact lists.
- Never email a company more than twice in a 90-day window.
- Respect every "no", "not now", "wrong person", and silence-after-three-touches.
- Never store credentials, API keys, or SMTP passwords in the repo.

**Volume caps:**

- New sending domain, weeks 1-3: 5-15/day while warming.
- Warmed dedicated domain: 40-60/day per mailbox, hard ceiling.
- Per company: 2 people maximum, ever.
- Per person: 3 touches maximum, then closed for 90 days.

If reply rate falls below ~3% or bounce rate exceeds 3%, **stop and fix targeting** -
do not increase volume.

## 3. High-Level Architecture

```text
ICP definition
  -> source companies
  -> enrich_leads.py        (firmographics, tech stack, ad presence)
  -> qualify (fit score)
  -> audit_site.py          (performance, SEO, CRO, technical signals)
  -> signal-to-service mapping
  -> contact research
  -> email drafts
  -> queue.csv
  -> send_emails.py
  -> SMTP (warmed secondary domain)
  -> tracker.csv
  -> IMAP scan: bounces + opt-outs + replies
  -> suppression.csv
  -> reconcile.py
  -> CRM handoff / next touch
```

Codex sits across the whole loop:

- Reads the ICP definition and service catalog.
- Sources and enriches companies.
- Runs the audit and extracts the strongest defensible signal.
- Finds and validates public contacts.
- Writes drafts tied to the specific finding.
- Runs dry-run checks.
- Sends only after explicit human approval.
- Updates tracker, suppression, and progress logs.

## 4. Workspace Layout

```text
hog-lead-outreach/
  AGENTS.md
  config/
    icp.md
    services.md
    proof-points.md
    disqualifiers.md
  assets/
    one-pager.pdf
    audit-template.md
  data/
    leads_raw.csv
    leads_qualified.csv
    tracker.csv
    suppression.csv
    bounced_addresses.csv
    audits/
    research/
  docs/
    hog-lead-outreach-playbook.md
  outreach/
    queue.csv
    cold_emails/
    LEAD_OUTREACH_FRAMEWORK.md
  scripts/
    enrich_leads.py
    audit_site.py
    score_leads.py
    verify_emails.py
    send_emails.py
    read_inbox.py
    reconcile.py
    suppression.py
  .superpowers/
    sdd/
      progress.md
```

The most important files:

- `config/icp.md`: who we target and who we refuse. Single source of truth.
- `config/services.md`: exact service catalog and what each one actually delivers.
- `config/proof-points.md`: approved, real, attributable client outcomes. **Only claims
  in this file may appear in an email.**
- `data/suppression.csv`: opt-outs and confirmed bounces. Checked before every write.
- `data/audits/<company>.md`: the reproducible evidence behind each email's claim.
- `outreach/queue.csv`: every queued email and its status.
- `data/tracker.csv`: append-only history of every touch and outcome.

## 5. Codex Setup

### 5.1 AGENTS.md

```md
# HOG Lead Outreach Agent Rules

- The goal is qualified B2B lead generation, not bulk marketing.
- Never store credentials in files, logs, or responses.
- Every drafted email MUST include the compliant footer block and unsubscribe link.
- Never queue a row without a matching audit file in data/audits/.
- Never state a metric or client outcome that is not in config/proof-points.md.
- Check data/suppression.csv and data/tracker.csv before every queue write.
- Max 2 contacts per company. Max 3 touches per contact. No touch 4.
- Prefer named decision-makers over generic mailboxes.
- Before sending, run a dry run and show the planned recipients and subject lines.
- The human must approve real sends.
- Log every sent, bounced, opted-out, replied, and skipped event.
```

### 5.2 Package as a Codex skill once stable

```text
~/.codex/skills/lead-outreach/
  SKILL.md
  references/
    icp-rules.md
    audit-playbook.md
    email-templates.md
    compliance.md
  scripts/
    scaffold_campaign.py
    validate_queue.py
  assets/
    queue-template.csv
    tracker-template.csv
```

### 5.3 MCP and browser tools

Useful connections: the CRM (HubSpot/Pipedrive), Google PageSpeed Insights API, Search
Console for our own properties, the Meta/Google Ad Library for ad-presence checks, and
the mail provider. Keep every credential scoped and revocable.

### 5.4 Subagents for research, not sending

- Agent A: source and enrich companies against the ICP.
- Agent B: run site audits and write `data/audits/*.md`.
- Agent C: find and validate named decision-makers.
- Agent D: draft email variants from the audit files.
- Main agent: dedupe, check suppression, queue, dry-run, send.

Never let multiple agents write `queue.csv` or send. The main agent owns final writes.

## 6. Sending Infrastructure

This is the part most agencies get wrong, and it is unrecoverable if you get it wrong.

### 6.1 Never cold-send from the primary domain

Buy a separate sending domain. If the primary is `hogmarketing.com`, register something
like `hogmarketing.co` or `gohogmarketing.com`, and redirect it to the main site. If the
cold domain gets blacklisted, client communications and internal mail are unaffected.

### 6.2 Authenticate properly

Configure on the sending domain, before the first send:

- **SPF** - authorize the sending provider only.
- **DKIM** - signing enabled and verified.
- **DMARC** - start at `p=none` with reporting, move to `p=quarantine` once clean.
- **Custom tracking domain**, or disable open-tracking entirely. Shared tracking
  domains are a common deliverability killer, and open-tracking pixels increasingly
  cost more in spam score than the data are worth.

### 6.3 Warm up

- Weeks 1-2: 5-10/day, mostly to engaged internal and partner addresses.
- Weeks 3-4: 15-25/day, introducing cold recipients.
- Week 5+: up to the 40-60/day ceiling.
- Run 2-3 mailboxes on the sending domain and rotate rather than pushing one past 60.

### 6.4 Credentials

Use an app password or provider API key, entered at the prompt, never inlined:

```zsh
printf "SMTP password: " >&2
read -rs SMTPPASS
printf "\n" >&2

SMTP_HOST="smtp.example.com" \
SMTP_USER="firstname@gohogmarketing.com" \
SMTP_PASSWORD="$SMTPPASS" \
REPLY_TO="firstname@hogmarketing.com" \
python3 scripts/send_emails.py --send --limit 20
```

Note the pattern: send from the cold domain, but set `Reply-To` to the real domain so
replies land in the normal inbox and build reputation on the real address.

## 7. Data Model

### 7.1 Qualified leads

`data/leads_qualified.csv`:

```csv
company,domain,tier,industry,size_band,country,fit_score,primary_signal,service_fit,audit_file,source,found_at
```

### 7.2 Queue

`outreach/queue.csv`:

```csv
company,domain,contact_name,contact_title,to_email,email_file,touch,status,sent_at,next_touch_at,audit_file,notes
```

Status values:

- `pending` - ready to send after approval.
- `sent` - successfully sent.
- `bounced` - delivery failure confirmed.
- `opted_out` - recipient asked to stop. Terminal, permanent.
- `replied` - any human reply. Pauses the sequence immediately.
- `hold` - ambiguity, needs a human decision.
- `skip` - intentionally not pursuing.
- `send_error` - SMTP failure. Investigate before retrying.
- `closed_no_reply` - three touches, no reply. Company locked for 90 days.

### 7.3 Tracker

`data/tracker.csv` is append-only:

```csv
timestamp,company,domain,contact_name,to_email,subject,touch,status,from_email,signal,service_pitched,audit_file,source,crm_synced
```

Statuses: `sent`, `bounced`, `opted_out`, `replied_positive`, `replied_negative`,
`wrong_person`, `meeting_booked`, `proposal_sent`, `won`, `lost`, `closed_no_reply`.

### 7.4 Suppression

`data/suppression.csv` - the most important file in the repo:

```csv
value,scope,reason,added_at,source
```

- `scope` is `email` or `domain`. A company-level opt-out suppresses the whole domain.
- `reason` is `opt_out`, `hard_bounce`, `complaint`, `existing_client`, `competitor`,
  `manual`.
- This file is **never** pruned. It only grows.

### 7.5 Draft format

Each draft in `outreach/cold_emails/` starts with headers, blank line, then the body.
The compliant footer is appended by the sender script, not written by hand - that way
it cannot be forgotten.

```text
TO: firstname.lastname@example.com
SUBJECT: checkout speed on mobile
TOUCH: 1
AUDIT: data/audits/example_ltd.md

Hi Firstname,

...
```

## 8. Research and Qualification Workflow

### 8.1 Define the ICP before sourcing anything

Write `config/icp.md` first. It should specify:

- Target industries, and explicitly excluded ones.
- Company size band and revenue proxy.
- Geography, and therefore which legal regime applies.
- Minimum digital maturity - they need a web presence to audit.
- Buying triggers we watch for.
- Hard disqualifiers.

### 8.2 Source the list

Legitimate sources only:

- Industry directories and trade association member lists.
- Local business registries and chambers of commerce.
- Google Maps / Business Profiles for local services.
- Ad libraries - companies actively spending are pre-qualified on budget.
- Job boards - a company hiring a marketing manager has a marketing budget.
- Conference exhibitor and sponsor lists.
- Our own inbound that went cold, and past-client referrals.

### 8.3 Run the audit - this is the core differentiator

`scripts/audit_site.py` should collect, per domain:

**Technical:**
- Core Web Vitals via PageSpeed Insights API, mobile and desktop.
- Time to first byte, total page weight, uncompressed assets.
- Mobile responsiveness failures.
- SSL validity and expiry.
- Broken internal links, 404s on key paths.
- Platform and stack detection.

**SEO:**
- Title/meta presence, length, and duplication.
- H1 structure, canonical tags, `robots.txt`, XML sitemap.
- Schema markup presence.
- Indexed page count.
- Rankings for the company's own core commercial terms.

**Conversion:**
- Presence and prominence of a primary CTA.
- Form length and friction.
- Trust signals - reviews, case studies, guarantees.
- Mobile click-to-call for local businesses.

**Marketing presence:**
- Are they running paid ads, and where do those ads land.
- Social posting cadence and recency.
- Blog/content recency.
- Email capture presence.

Write results to `data/audits/<company>.md` with the raw evidence and timestamp. **The
email cites this file. If we cannot reproduce the finding on request, we do not send.**

### 8.4 Score and cut

Run `score_leads.py` against the framework's 0-2 scoring. Only `fit_score >= 5`
proceeds. Everything below is written to `leads_raw.csv` with a reason and dropped.

Being ruthless here is what keeps reply rates high. Most sourced companies should die
at this step. If more than half survive, the ICP is too loose.

### 8.5 Verify before queueing

```zsh
rg -n "example.com|firstname.lastname@example.com" \
  outreach/queue.csv data/tracker.csv data/suppression.csv
```

Check:

- Contacted before? Opted out? Existing client? Hard-bounced?
- Company already at the 2-contact cap?
- Is there an audit file with a real, dated finding?
- Is the signal mapped to a service we actually sell?

## 9. Writing the Emails

Touch 1 target: 90-130 words. Shorter than job outreach - the reader owes you nothing.

Shape:
1. Greeting with the person's first name.
2. The observed signal, specific and verifiable.
3. The plausible business implication, hedged honestly.
4. One real proof point from `config/proof-points.md`.
5. One low-friction ask.
6. Signature + compliant footer (auto-appended).

Avoid:
- "I hope this email finds you well."
- "I came across your website and was impressed."
- Fabricated urgency, fake `Re:` subjects, false scarcity.
- Listing every service. Pitch one.
- Percentage claims without a named, real source.
- Attachments on touch 1.

### 9.1 Technical-signal template (Tier A, owner)

```text
TO: owner@example.com
SUBJECT: mobile load time on the booking page

Hi <Name>,

Your booking page takes about <X>s to load on mobile - I ran it through PageSpeed
this morning. For a business where most traffic arrives on a phone, that usually
means a meaningful share of people leave before the form renders.

We fixed a similar setup for <Real Client>, <one-line real outcome>.

I put the findings in a two-page breakdown. Want me to send it over? No obligation
either way.

Best,
<Name>
```

### 9.2 Paid-media-signal template (Tier B, marketing manager)

```text
TO: firstname.lastname@example.com
SUBJECT: your <platform> ads and the page they land on

Hi <Name>,

I saw you're running <platform> ads for <product//service>. They point at
<page>, which is a general page rather than a dedicated landing page - so
the spend is doing work the page isn't set up to convert.

We rebuilt the post-click path for <Real Client> and <one-line real outcome>.

Worth a 15-minute look at your current numbers? Happy to just send notes instead.

Best,
<Name>
```

### 9.3 SEO-signal template (Tier B/C)

```text
TO: firstname.lastname@example.com
SUBJECT: <company> ranking for <core term>

Hi <Name>,

<Company> currently sits around position <N> for "<core commercial term>" - the
term your buyers actually search. The pages that outrank you aren't stronger on
substance; they're structured better technically.

<One sentence naming the specific fixable cause, from the audit.>

We handled the same problem for <Real Client>: <real outcome>.

Want the breakdown of what's holding the page back?

Best,
<Name>
```

### 9.4 Touch 2 - deliver value unasked

```text
Hi <Name>,

Following up with one more thing I noticed: <second concrete finding>.

That one's a quick fix - your developer can do it without us.

Still happy to send the full breakdown if it's useful.

Best,
<Name>
```

### 9.5 Touch 3 - the close-out

```text
Hi <Name>,

I'll assume this isn't a priority right now and stop here.

If it becomes one, the audit is sitting in a folder with your name on it - just
reply and I'll send it, no strings.

Best,
<Name>
```

The close-out consistently outperforms the other touches. It works because it is true.
Do not turn it into a fake-deadline email.

### 9.6 The mandatory footer

Appended by `send_emails.py` to every outbound message:

```text
--
<Sender Name> | HOG Marketing
<full postal address>
<phone> | hogmarketing.com

You received this because your business appeared to be a fit for our services.
Don't want to hear from us again? Reply "unsubscribe" or click here: <one-click link>
```

## 10. Sending Workflow

### 10.1 Dry run first, always

```zsh
python3 scripts/send_emails.py --limit 20
```

Expected output:

```text
DRY   Example Ltd -> firstname.lastname@example.com | mobile load time on the booking page | touch 1 | audit OK
Dry run complete. Re-run with --send to actually send.
```

Stop and fix if you see `BLOCK`, `NO_AUDIT`, `SUPPRESSED`, `CAP_EXCEEDED`, or any
recipient you did not expect.

### 10.2 Send after human approval

```zsh
printf "SMTP password: " >&2
read -rs SMTPPASS
printf "\n" >&2

SMTP_HOST="smtp.example.com" \
SMTP_USER="firstname@gohogmarketing.com" \
SMTP_PASSWORD="$SMTPPASS" \
REPLY_TO="firstname@hogmarketing.com" \
python3 scripts/send_emails.py --send --limit 20 --delay 90
```

The sender must:

- Refuse to send any row lacking an audit file.
- Refuse any address or domain in suppression.
- Append the compliant footer and a unique unsubscribe token.
- Randomize the delay between sends (60-180s), not send in a burst.
- Log to `data/tracker.csv` and update `queue.csv`.
- Stop the whole batch on the first authentication failure.

### 10.3 Verify

```zsh
python3 - <<'PY'
import csv
from collections import Counter

for path in ["outreach/queue.csv", "data/tracker.csv"]:
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    print(path, Counter(r.get("status", "") for r in rows))
PY
```

## 11. Inbox, Bounce, and Opt-Out Workflow

Run this **before** queueing anything new, every single day.

```zsh
printf "IMAP password: " >&2
read -rs IMAPPASS
printf "\n" >&2

IMAP_HOST="imap.example.com" \
IMAP_USER="firstname@gohogmarketing.com" \
IMAP_PASSWORD="$IMAPPASS" \
python3 scripts/read_inbox.py
```

`read_inbox.py` should classify every message into:

- **Hard bounce** -> `bounced_addresses.csv` -> suppression, scope `email`.
- **Soft bounce** -> retry once after 72h, then treat as hard.
- **Opt-out** - any of "unsubscribe", "remove me", "stop", "take me off", or a curt
  "no" -> suppression, scope `domain`, within 24 hours. When in doubt, suppress.
- **Complaint / angry reply** -> suppression at domain scope, and flag for human review
  of what went wrong in targeting.
- **Wrong person** -> `wrong_person`; may re-route once to the named referral only.
- **Positive reply** -> `replied_positive`, pause sequence, alert the human immediately.
- **Negative reply** -> `replied_negative`, pause sequence, close for 90 days.

Then:

```zsh
python3 scripts/reconcile.py
```

which marks the queue, appends to the tracker, and grows suppression. Suppression is
never pruned.

### 11.1 Handling a bounce

Replace a bounced address only when the company is still worth pursuing, a different
named public contact exists, and the company is under the 2-contact cap. Never guess
three patterns and send all three.

## 12. Reply Handling and CRM Handoff

The moment a human replies, the automation's job is over.

- Pause all remaining touches for that company immediately.
- Create or update the CRM deal with the audit file attached.
- Hand to a human within one business hour during working hours.
- Log the outcome back to `tracker.csv` so targeting can learn from it.

Track the funnel honestly:

```text
sent -> delivered -> replied -> positive -> meeting booked -> proposal -> won
```

Reply rate is a vanity metric on its own. **Meetings booked per 100 sent** is the number
that tells you whether the targeting works.

## 13. Daily Operating Checklist

1. Read replies. Handle positives first - within the hour.
2. Run inbox scan; classify bounces, opt-outs, complaints.
3. Reconcile and update suppression.
4. Review yesterday's metrics: bounce rate, reply rate, complaint count.
5. If bounce rate > 3% or any complaint arrived - stop sending, fix targeting.
6. Source and enrich the day's new companies.
7. Run audits; write `data/audits/*.md`.
8. Score; cut everything under 5.
9. Find named decision-makers; verify addresses.
10. Draft emails from audit findings.
11. Queue as `pending`.
12. Dry run.
13. Human approves.
14. Send with delays.
15. Queue tomorrow's follow-up touches.
16. Log the block in `.superpowers/sdd/progress.md`.

## 14. Progress Log Template

```md
Campaign block YYYY-MM-DD:
- Companies sourced / qualified / cut:
- Audits run:
- Touch 1 / 2 / 3 sent:
- Sending mailbox:
- Bounces / opt-outs / complaints:
- Replies (positive / negative / wrong person):
- Meetings booked:
- Targeting lesson learned:
- Verification:
```

## 15. Metrics and When to Stop

| Metric | Healthy | Warning | Stop and fix |
|---|---|---|---|
| Hard bounce rate | < 2% | 2-3% | > 3% |
| Reply rate (all) | > 8% | 4-8% | < 3% |
| Positive reply rate | > 3% | 1-3% | < 1% |
| Spam complaints | 0 | any | > 0.1% |
| Meetings per 100 sent | > 2 | 1-2 | < 1 |

Low reply rate is almost never a copy problem. It is a targeting problem or a signal
problem. Adding volume to bad targeting just burns the domain faster.

## 16. Troubleshooting

**Everything lands in spam.** Check SPF/DKIM/DMARC pass on a seed test. Disable open
tracking. Drop links from touch 1. Reduce volume and re-warm. Check the domain against
public blacklists.

**High bounce rate.** Stop for the day. The pattern-guessing is too loose, or the source
list is stale. Verify before queueing, and prefer companies where a named address is
publicly published.

**Replies say "we already have an agency."** That is a targeting signal, not a rejection
to argue with. Log it, close the company, and add "already agencied" detection to the
qualification step where possible.

**Someone complains about being contacted.** Suppress the domain immediately, reply once
with a plain apology and confirmation of removal, then review how they entered the list.
Do not argue. Document it.

**Queue CSV looks corrupted.** Commas or newlines in an unquoted field. Edit with Python
CSV writers, never a hand-edited spreadsheet export.

**An audit finding turns out to be wrong.** Correct it immediately and in writing. One
honest correction costs less than the reputation of sending unverified claims.

## 17. Starter Commands

```zsh
mkdir -p config assets data/audits data/research docs \
         outreach/cold_emails scripts .superpowers/sdd

printf "company,domain,contact_name,contact_title,to_email,email_file,touch,status,sent_at,next_touch_at,audit_file,notes\n" > outreach/queue.csv
printf "timestamp,company,domain,contact_name,to_email,subject,touch,status,from_email,signal,service_pitched,audit_file,source,crm_synced\n" > data/tracker.csv
printf "value,scope,reason,added_at,source\n" > data/suppression.csv
printf "bounced_address,company,bounce_type,detected_at\n" > data/bounced_addresses.csv
```

## 18. Quality Bar Before Every Send

Every row must pass all of these:

- The company matches the ICP and scored 5+.
- An audit file exists, is dated, and the finding is reproducible today.
- The signal maps to a service HOG actually sells.
- The recipient owns, or clearly influences, the number that signal affects.
- The email cites only claims present in `config/proof-points.md`.
- The address is not in suppression and has not bounced.
- The company is under the 2-contact cap and the person under the 3-touch cap.
- The footer, postal address, and unsubscribe link are present.
- The human approved this batch.

If any item fails, do not send.

## 19. The Core Principle

The system should make lead generation more *selective*, not more voluminous.

```text
tighter targeting -> real observed signal -> specific honest message ->
cleaner tracking -> faster learning -> better next batch
```

Run the pipeline like a data system, but write every email like a person who actually
looked at their website. Because you did - that is the entire product.
