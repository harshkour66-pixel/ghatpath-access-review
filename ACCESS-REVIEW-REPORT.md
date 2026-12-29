# Q3 2026-27 User Access Review — Ghatpath Coach Lines (fictional)

Prepared by: Harshdeep Kour Raina · Date: 30 November 2026 · Review date: 30 November 2026

---

## 1. Summary

We reviewed **261 accounts** across four systems (`directory`: 117, `booking_console`: 98, `finance`: 16, `vpn`: 30) plus **264 VPN sessions** against `hr/hr_roster.csv` (210 unique employees, 25 leavers), `hr/contractors.csv` (14 contractors, 3 expired), and `policy/ACCESS-POLICY.md` as of **30 November 2026 09:00 IST**. We raised **48 findings**: **3 Critical**, **22 High**, **12 Medium**, and **11 Low**. **Today's top priority:** escalate and immediately disable the enabled accounts of former employees **Aarti Deshpande (`GCL-0181`)** — who has 2 post-exit VPN sessions (~1.00 GB outbound) and a post-exit directory logon — and **Ashwini Ghorpade (`GCL-0138`)** — who has a post-exit Booking Console login — while preserving all logs and **not** contacting either former employee (see [ESCALATION.md](ESCALATION.md)).

## 2. Findings by type and system

| finding_type | directory | booking_console | finance | vpn | booking_console+finance | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| POST_EXIT_ACTIVITY | 1 | 1 | 0 | 1 | 0 | 3 |
| LEAVER_ENABLED | 2 | 3 | 1 | 3 | 0 | 9 |
| CONTRACTOR_EXPIRED | 1 | 1 | 0 | 1 | 0 | 3 |
| UNMATCHED_ACCOUNT | 1 | 1 | 1 | 1 | 0 | 4 |
| SOD_CONFLICT | 0 | 2 | 2 | 0 | 2 | 6 |
| EXCESS_ROLE | 0 | 4 | 3 | 1 | 0 | 8 |
| UNREGISTERED_SERVICE | 1 | 1 | 1 | 0 | 0 | 3 |
| ORPHANED_OWNER | 1 | 0 | 0 | 0 | 0 | 1 |
| DORMANT | 6 | 2 | 1 | 2 | 0 | 11 |
| **Total** | **13** | **15** | **9** | **9** | **2** | **48** |

**By severity:** Critical: **3** · High: **22** · Medium: **12** · Low: **11** · Total: **48**.

## 3. Top three risks

1. **Post-exit access with ~1.00 GB outbound VPN transfer (`F-001`, `F-002`, `F-003` — Critical).** Former Fleet Engineer Aarti Deshpande (`GCL-0181`, exited 14 Nov 2026) kept enabled `directory` and `vpn` accounts. Two VPN sessions (`VS100227`, `VS100247`) started after exit from a new IP (`192.0.2.201`, vs pre-exit `198.51.100.23`) and sent **1,002,455,545 bytes (~1.00 GB)** outbound; her directory account also logged on 55 seconds after `VS100247` started. Separately, former Counter Clerk Ashwini Ghorpade (`GCL-0138`, exited 31 Oct 2026) logged into Booking Console on 02 Nov 2026 10:12 IST. **Why it matters:** A coach operator holds passenger PII, fare/route schedules, supplier contracts, and live ticket/refund workflows; unauthorized post-exit sessions create immediate data-exfiltration and fraud exposure. **Fix:** Escalate today, disable accounts, preserve logs, investigate data accessed, do not contact the former employees, and automate same-day HR-to-IT offboarding across all four systems.
2. **Lingering privileged leaver/expired-contractor access and unmatched accounts (`F-004`–`F-015`, `F-022`–`F-025` — High).** Nine enabled leaver accounts remain active — including `madhuri.gavade` (`GCL-0037`) in the VPN **`admin`** group, `GCL0182` (`harshad.shaikh`) with `ap_clerk|payment_creator|gl_viewer` in `finance`, and `pallavi.hiremath@ghatpath.example` (`GCL-0049`, `Locked` but still treated as enabled) — plus 3 expired contractor accounts (`CTR-04` Seema Pujari in `directory` and `booking_console`; `CTR-12` Kailas Sawant in `vpn` `vendor` group). Four enabled person accounts cannot be matched to anyone (`test.booking`, `training01@ghatpath.example`, `GCL0999`, `r.kulkarni`). **Why it matters:** Local VPN and standalone Booking/Finance accounts bypass directory disabling, giving former staff or unknown users unattributed access to payments, refunds, and internal networks. **Fix:** Disable within 1 working day (notify sponsors for contractors), require verified owners for any needed generic/training accounts, and enforce a single joiner/mover/leaver checklist covering all four systems.
3. **Segregation-of-duties (SoD) conflicts and shared finance login (`F-016`–`F-021`, `F-037` — High/Medium).** Six SoD conflicts allow single users to create and approve payments (`GCL0093` Rakesh Kamat, `SOD-1`), add vendors and approve payments (`GCL0013` Ganesh Naik, `SOD-2`), raise and approve refunds (`ashwini.jagtap@ghatpath.example` and `manisha.mane@ghatpath.example`, `SOD-3`), or approve refunds and create bank payments (`GCL-0053` Aarti Bhosale and `GCL-0088` Madhuri Lokhande, `SOD-4`). In addition, `ACCTSHARED` (`ap_clerk|gl_viewer`) is enabled in `finance`, where shared logins are prohibited. **Why it matters:** Ticket refunds and supplier bank payments are direct cash-out flows; without SoD and individual accountability, fraudulent refunds or fictitious vendor payments can be pushed through undetected. **Fix:** Remove conflicting roles (or document signed compensating controls), immediately retire `ACCTSHARED` in favor of named accounts, and fix the role matrix itself (see Section 4).

## 4. Problems in the role matrix itself

Two SoD conflicts are built directly into `policy/role_matrix.csv` rather than caused by admin error:

- **`Finance Manager` → `SOD-2` (`vendor_master` + `payment_approver` in `finance`):** Causes `F-017` (`GCL-0013` Ganesh Naik). A single Finance Manager can add a supplier and approve payments to it. **Suggested fix:** Move `vendor_master` to an independent role (e.g., Procurement / Accounts Master Data or MD-approved workflow) or require secondary approval for new/changed bank details and first payments.
- **`Refunds Officer` → `SOD-4` (`refund_approver` in `booking_console` + `payment_creator` in `finance`):** Causes `F-020` (`GCL-0053` Aarti Bhosale) and `F-021` (`GCL-0088` Madhuri Lokhande). The same person can approve a customer refund and initiate the bank payout. **Suggested fix:** Split refund approval from payment creation (e.g., remove `payment_creator` from `Refunds Officer` so Accounts Executive creates the payout after documented refund approval), or document a formal compensating control with independent Finance Manager reconciliation and audit logging.

*(Note: `SOD-1` on `GCL-0093` and `SOD-3` on `GCL-0116`/`GCL-0198` are **not** matrix flaws — they came from excess roles granted beyond the matrix.)*

## 5. Problems in the data

| # | Problem | Example (file and value) | How we handled it |
| --- | --- | --- | --- |
| 1 | Mixed date formats in HR roster (`DD-MM-YYYY`: 180 dates vs `YYYY-MM-DD`: 61 dates) | `hr/hr_roster.csv`: `GCL-0001` has `19-01-2026` while `GCL-0037` has `2026-09-30` | Parsed both formats explicitly with strict regex checks; confirmed no invalid months (`m > 12`). |
| 2 | Different timestamp formats and time zones (UTC vs IST) | `exports/vpn_sessions.csv`: `2026-11-14T19:05:33Z` (UTC); `exports/finance_users.csv`: `2026-11-28 03:08:11 UTC`; `exports/booking_console_users.csv`: `02/11/2026 10:12` (IST `DD/MM/YYYY`) | Parsed each export in its native timezone and converted all UTC timestamps to IST (+05:30) before comparing against HR dates and the 01 Sep 2026 00:00 IST cutoff (e.g., correctly separating `kavita.chougule` 01 Sep 01:30 IST from `lakshmi.mane` 31 Aug 22:30 IST). |
| 3 | Duplicate HR record (rehire) | `hr/hr_roster.csv`: `GCL-0060` (Komal Salunkhe) appears twice (`2021-07-01` Left `2025-03-31`, and `2026-02-02` Active) | Selected the row with the latest `join_date` (`2026-02-02`), treating her as currently Active. |
| 4 | Name formatting, extra spaces, and legacy surname mismatch | `hr/hr_roster.csv`: 9 rows in `LASTNAME, Firstname` format (`"MORE, Nikhil"`), 5 rows with extra spaces (`" Bhagyashree  Pujari"`), and `GCL-0200` is `Snehal Kamat` in HR vs `Snehal Naik` in directory | Normalized case, whitespace, and `LASTNAME, Firstname` order when matching blank-ID directory rows; matched `GCL-0200` via `employee_id`. |
| 5 | Blank `employee_id` values in directory (14 user accounts) | `exports/directory_accounts.csv`: `ext.seema.pujari` (blank ID, matches `CTR-04` by email), `ankita.chougule` (matches by unique name), `test.booking` (unmatched) | Applied Section 6 fallback order: contractor email first, then unique normalized name; left ambiguous/absent names unmatched. |
| 6 | Legacy email domain and mixed case in Booking Console | `exports/booking_console_users.csv`: 16 `@ghatpathcoaches.example` rows (e.g., `anand.lokhande@ghatpathcoaches.example`) and 8 uppercase/mixed-case emails (e.g., `SARIKA.NAIK@GHATPATH.EXAMPLE`) | Lowercased and mapped `@ghatpathcoaches.example` → `@ghatpath.example` for directory lookup, while preserving the exact export spelling in `findings.csv`. |
| 7 | Non-standard "enabled" values and hyphen-stripped finance IDs | `exports/booking_console_users.csv`: `status = Locked` (`pallavi.hiremath@ghatpath.example`, `smita.kore@ghatpath.example`); `exports/finance_users.csv`: `user_code = GCL0182`, `active = Y`; `exports/vpn_accounts.csv`: `enabled = yes` | Applied Section 4 table (treating `Locked` as enabled) and mapped `GCL####` → `GCL-####` in `finance`. |
| 8 | Stale roles after internal job transfers (4 employees) | `hr/hr_roster.csv`: `GCL-0036` Kedar Chougule (Team Lead → Route Planner on `17-08-2026`), `GCL-0040` Sameer Dessai (Accounts Exec → Depot Supervisor on `01-09-2026`), `GCL-0086` Ajay Chavan (IT Support → Marketing Exec on `2026-10-05`), `GCL-0154` Rajesh Mane (Booking Agent → Team Lead on `2026-07-01`) | Checked permissions against each employee's **current** `job_title`, flagging retained old roles for `GCL-0036`, `GCL-0040`, and `GCL-0086` (`GCL-0154` matched his new role). |

## 6. Method

All 261 accounts were matched following Section 6 of `policy/ACCESS-POLICY.md` and saved in `identity_map.csv`:

- `employee_id`: **99** (`directory`)
- `contractor_email`: **1** (`directory` — `ext.seema.pujari`)
- `name`: **11** (`directory`)
- `directory_email`: **90** (`booking_console`)
- `user_code`: **13** (`finance`)
- `vpn_username`: **29** (`vpn`)
- `non_person`: **12** (4 `directory`, 6 `booking_console`, 2 `finance`)
- `unmatched`: **6** (4 enabled → `AR-6`: `test.booking`, `training01@ghatpath.example`, `GCL0999`, `r.kulkarni`; 2 disabled → no finding: `old.trainee`, `training02@ghatpath.example`)

*(Note on precedence: `AR-1`/`AR-3` suppressed `AR-4`, `AR-5`, and `SOD` findings on those accounts/people; `AR-2` was always raised in addition to `AR-1`/`AR-3`; `AR-4` and `SOD` were both raised where applicable.)*

**Tools & repeatability:** Implemented in Python 3.12 (standard library only) in `run_review.py`. Anyone can reproduce both `identity_map.csv` and `findings.csv` and validate formatting with:

```powershell
python run_review.py
python tools/check_findings.py findings.csv
```

The checker reported **`17 PASS, 0 FAIL`** (full output pasted in `README.md`).

## 7. Limits

- **Point-in-time snapshot (30 Nov 2026 09:00 IST):** Changes after export time and detailed activity history (only *last* logon/login was provided for `directory`, `booking_console`, and `finance`) could not be inspected. Next time, ask for full 90-day authentication audit logs for all systems, not just last-logon timestamps.
- **No transaction/application logs:** We cannot see *which* files or data were transferred during `aarti.deshpande`'s ~1.00 GB VPN sessions or what `ashwini.ghorpade@ghatpath.example` viewed/edited on 02 Nov 2026. Next time, request firewall/proxy, file-server, and Booking Console audit logs.
- **No VPN history older than 1 Sep 2026 & no created dates in Booking/Finance:** Dormancy checks relied on `vpn_sessions.csv` (90-day window) and HR `join_date`/`access_start` for never-used Booking/Finance accounts.
- **No signed exception register or MFA status:** We could not verify whether any SoD conflict had a pre-approved compensating control, or whether accounts use MFA/SSO. Next time, include the exception register and MFA enforcement export.
- **No confirmation of legitimate service/shared account usage:** `svc-gps-import`, `relief.counter@ghatpath.example`, and `r.kulkarni` require IT/owner confirmation.
