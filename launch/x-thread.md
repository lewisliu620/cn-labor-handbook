# X (Twitter) 发布串 · 5–8 条英文推文

> 仓库地址：`github.com/lewisliu620/cn-labor-handbook`；未建远端前不发。

**1/8**
I built a free, offline Chinese handbook for hospital visits & medical insurance reimbursement: 37 entries, every rule linked back to the official law/regulation and article number. No account, no CDN, works on a phone browser. `github.com/lewisliu620/cn-labor-handbook`

**2/8**
What's inside:
- Visit timeline & time limits
- Document/evidence checklists
- Reimbursement rules (deductible, rate, cap, critical illness cover)
- Copy-ready templates (filing, records copy, manual reimbursement)
- FAQ + regional-variation notes

**3/8**
Evidence levels per entry: law / administrative regulation / departmental rule / normative document / official interpretation / local rule / practical advice. Sources checked accessible on 2026-12-15 — no invented local thresholds, case payouts, or case IDs.

**4/8**
A pure front-end estimator: pooled-fund payout and critical-illness second-layer reimbursement. Result shows the formula + the law citation. Inputs never leave the device. Core formula unit-tested in Node.

**5/8**
Stack is deliberately boring: Python 3 standard library generator, vanilla HTML/CSS/JS, single inlined `dist/index.html`. Validation script checks entry count, required fields, source refs, official-domain URL whitelist, and that the bundle has zero external assets.

**6/8**
Honest non-goals: no lawyer referral, no paid consultation, no scraping judgments/records, no diagnosis or treatment advice. Regional numbers are left as "follow your local insurer" rather than guessed.

**7/8**
Why this gap: search turned up full-law reference apps and broad life guides, but little that organizes the actual办事 path (what to file, what to keep, how settlement works) with traceable official sources and an offline bundle.

**8/8**
 contributions welcome: fix a stale article, add a missing high-frequency scenario, or flag a broken official link. Format and source rules are in the README. Chinese README + PLAN with competitor survey included.
