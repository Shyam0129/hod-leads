# HOG Marketing - Cold Lead Outreach Framework

The goal: get one well-aimed email to the **person who owns the revenue problem we can
fix** - not a blast, not always the CEO. One company, one clean thread, one specific
observation about their business.

The difference from job outreach: this is **commercial email**. It is legally regulated
(CAN-SPAM / GDPR / PECR / CASL). Every rule below that looks like bureaucracy is either
a legal requirement or a deliverability requirement. Do not skip them.

---

## Step 0 - The non-negotiable rules

1. **Every email carries an opt-out and a real postal address.** No exceptions, ever.
   Enforced in the send template, not left to the writer.
2. **Honor opt-outs within 24 hours,** permanently, at the domain level if requested.
   `data/suppression.csv` is checked before every queue write and every send.
3. **Check the tracker first.** If the company is already in `data/tracker.csv` as
   contacted, replied, opted-out, or an existing client - stop.
4. **Never send cold volume from the primary company domain.** Use a warmed secondary
   domain (see playbook Section 6). A burned primary domain kills client comms too.
5. **Personalize to an observed signal**, not to the industry. "I noticed your booking
   page loads in 6.2s on mobile" is a signal. "I loved your website" is spam.
6. **Never fabricate an audit finding.** Every claim in the email must be reproducible
   on demand, because the first reply is often "prove it."
7. **Max 3 touches per person, max 2 people per company**, then the company is closed
   for 90 days.

---

## Step 1 - Qualify the company (decides IF we contact at all)

Score each lead 0-2 on four axes. **Contact only at 5+.**

| Axis | 0 | 1 | 2 |
|---|---|---|---|
| **Budget signal** | Solo operator, no ad spend | Small team, some spend | Running paid ads / has in-house marketer |
| **Pain signal** | Site is clean and fast | One clear gap | Multiple stacked gaps (see Step 3) |
| **Service fit** | Needs nothing we sell | Needs one service | Needs a marketing + technical bundle |
| **Reachability** | Only a contact form | Generic mailbox | Named decision-maker findable |

Also hard-disqualify:

- Existing client, or in an active deal in the CRM.
- Competitor agency.
- Regulated verticals we do not serve (define this list before launch).
- Anyone previously opted out, at company level.

---

## Step 2 - Classify the tier (decides WHO to target)

| Tier | Size / Shape | PRIMARY target | Secondary | Never |
|---|---|---|---|---|
| **A** | Local SMB, 1-20 staff, owner-operated | **Owner / Founder / MD** | Ops manager | `info@` unless it is the only path |
| **B** | Mid-market, 20-200, has a marketing function | **Marketing Manager / Head of Marketing** | Head of Ecommerce / Growth | CEO, `info@` |
| **C** | 200+, formal procurement | **Director/VP Marketing** for the specific brand or region | Head of Digital, or Web/Platform lead for technical scope | CEO, founder |
| **D** | Ecommerce / DTC, any size | **Head of Ecommerce** or founder if <20 staff | Performance marketing lead | Customer service |

Rule of thumb: **the smaller the company, the higher you go; the bigger the company,
the more you target the specific function that owns the number we can move.**

For Tier C, expect a procurement/RFP path. The cold email's job is to get onto the
vendor list, not to close.

---

## Step 3 - Map the SIGNAL to the service (this is the whole pitch)

The hook is always an observed defect or opportunity. Run the audit before writing.

| Observed signal | Service to lead with | Owner to email |
|---|---|---|
| Mobile LCP > 4s, poor Core Web Vitals | Technical / performance optimization | Head of Digital, or owner (Tier A) |
| Running Meta/Google ads to a weak landing page | CRO + landing page build | Performance marketing lead |
| Ranks page 2-3 for its own core commercial terms | SEO | Marketing Manager |
| No schema, broken canonicals, thin meta data | Technical SEO | Web lead / Marketing Manager |
| Ecommerce with no abandoned-cart flow | Lifecycle / email marketing | Head of Ecommerce |
| Site on an aging stack, or visibly unmaintained | Web development / replatform | Owner / CTO |
| Strong product, near-zero organic content | Content + SEO | Head of Marketing |
| Just raised funding, or hiring marketers | Retainer / full-service | Founder (A) or Head of Marketing (B) |
| Expanding to a new city or country | Local SEO + paid | Marketing Manager |

If two or more signals stack, **lead with the one with the clearest revenue link**, and
mention the second in one clause. Never list all of them - a list reads like a template.

---

## Step 4 - Find the named person (in priority order)

1. **The company site** - Team / About / Leadership page.
2. **LinkedIn** - `<Company> (marketing OR ecommerce OR growth)`, filter People.
3. **Companies House / local business registry** - directors, for Tier A.
4. **Press releases, podcast appearances, conference speaker lists.**
5. **Google Business Profile owner responses** - often the actual owner, for Tier A.

Record: full name, exact title, the source URL, and the date found.

Never buy a scraped list. Never use a contact obtained outside a lawful basis.

---

## Step 5 - Resolve and verify the address

1. **Find the pattern** from any known public address on the domain
   (`first.last@`, `first@`, `f.last@`, `firstlast@`).
2. **SMTP-verify** (MX lookup + RCPT probe) where the host permits it.
   - Microsoft 365 (`*.mail.protection.outlook.com`) and catch-alls cannot be verified.
     Use the dominant pattern and watch for the bounce.
3. **Never send to more than one guessed pattern for the same person.** Guess-and-blast
   is the fastest way to a spam-trap hit and a dead sending domain.
4. **Bounce ladder** (only after a confirmed bounce):
   `first.last@` -> `first@` -> `f.last@` -> named second contact -> drop the company.

---

## Step 6 - Write the email (structure)

Target 90-130 words for touch 1. Shorter than job outreach, because the reader owes
you nothing.

- **Subject:** the observation, lowercase, no hype, no "Re:" tricks, ASCII only.
  Good: `booking page speed on mobile`. Bad: `Grow Your Revenue 300%!!`
- **Line 1 - the signal.** One specific, verifiable thing observed on their property.
- **Line 2 - the implication.** What it plausibly costs them, stated with hedged
  language, never a fabricated number.
- **Line 3 - the proof.** One comparable client outcome, real and attributable.
- **Line 4 - the ask.** One low-friction CTA. Prefer "want me to send the 2-page
  breakdown?" over "book a call" on touch 1.
- **Footer:** sender name, HOG Marketing, postal address, one-click unsubscribe.

Never attach anything on touch 1. Attachments on cold mail hurt deliverability and
trust. Send the audit only after they say yes.

---

## Step 7 - Sequence, send, log

- Touch 1: the signal email.
- Touch 2 (+4 business days): deliver value unasked - one extra finding, two lines.
- Touch 3 (+7 business days): the close-out. "Assuming this isn't a priority - I'll
  stop here. Happy to leave the audit with you either way."
- **Then stop.** No touch 4. The close-out email has the highest reply rate in the
  sequence precisely because it is credible.

Log every touch to `data/tracker.csv`. Sync replies to the CRM as a real deal stage.
Respect the daily ceiling per sending mailbox (see playbook Section 6).

---

## Quick reference - the decision in one line

> Score the lead -> classify the tier -> run the audit to find a signal -> map the
> signal to the service -> find the named owner of that number -> verify the address ->
> one honest, specific, compliant email -> three touches max -> log it.
