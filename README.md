# Task 2: Quarterly User Access Review

**Prepared by:** Harshdeep Kour Raina · **Company:** Ghatpath Coach Lines Pvt Ltd (fictional) · **Review date:** Monday 30 November 2026 (exports taken 09:00 IST)

---

## 1. Policy Summary (Step 1)

From `policy/ACCESS-POLICY.md`:
- **Review date:** Monday **30 November 2026** (all four exports taken at **09:00 IST**).
- **When access must end:** `exit_date` (employees) and `access_end` (contractors) are the **last allowed calendar day in IST** — access must stop after **23:59:59 IST** on that day.
- **How fast findings must be fixed (Section 8):**
  - **Post-exit activity (`Critical`):** Escalate to the security lead **today**, disable all of the person's accounts, keep all logs, and **do not contact** the former employee.
  - **Leaver account still enabled / Expired contractor / Unmatched account (`High`):** Disable within **1 working day** (and notify the sponsor for expired contractors).
  - **Excess roles / Unregistered service account / Orphaned owner (`Medium`):** Fix within **5 working days**.
  - **Dormant account (`Low`):** Ask the manager to confirm within **10 working days**, otherwise disable.

---

## 2. Leavers & Expired Contractors With Access Still On

Below are all **former employees (leavers)** and **expired contractors** whose accounts are still enabled across all four systems (including `directory`, `vpn`, `booking_console`, and `finance`). Note that `status = Locked` in `booking_console` counts as enabled per policy because admins can unlock it in seconds.

| Person | System | Problem | What to do |
| --- | --- | --- | --- |
| **Aarti Deshpande** (`GCL-0181`, Fleet Engineer) — left **14 Nov 2026** | `vpn` (`aarti.deshpande`) | **CRITICAL — Post-exit activity & enabled:** Account is still `enabled = yes` (`staff`). **2 VPN sessions started after exit** from a new IP `192.0.2.201`: `VS100227` (15 Nov 2026 00:35:33 IST, 389.6 MB out) and `VS100247` (21 Nov 2026 22:10:12 IST, 612.9 MB out) — **~1.00 GB outbound total**. | **Escalate to the security lead today as a possible incident.** Disable all of her accounts immediately, keep all logs, and **do not contact** her. |
| **Aarti Deshpande** (`GCL-0181`, Fleet Engineer) — left **14 Nov 2026** | `directory` (`aarti.deshpande`) | **CRITICAL — Post-exit activity & enabled:** Account is still `enabled = TRUE` with a post-exit logon on **21 Nov 2026 22:11:07 IST** (55 seconds after VPN session `VS100247` started). | **Escalate to the security lead today as a possible incident.** Disable all of her accounts immediately, keep all logs, and **do not contact** her. |
| **Ashwini Ghorpade** (`GCL-0138`, Counter Clerk) — left **31 Oct 2026** | `booking_console` (`ashwini.ghorpade@ghatpath.example`) | **CRITICAL — Post-exit activity & enabled:** Account is still `status = Active` (`agent`) with a post-exit login on **02 Nov 2026 10:12 IST**. *(Her directory account is already disabled.)* | **Escalate to the security lead today as a possible incident.** Disable her Booking Console account immediately, keep all logs, and **do not contact** her. |
| **Madhuri Gavade** (`GCL-0037`, IT Support Engineer) — left **30 Sep 2026** | `vpn` (`madhuri.gavade`) | **High — Leaver enabled (Admin!):** Account is still `enabled = yes` in the **`admin`** VPN group. *(Note: her last VPN session `VS100090` started 30 Sep 2026 23:40:04 IST — 20 min before her exit cutoff — so it is not post-exit activity.)* | Disable within **1 working day**. |
| **Harshad Shaikh** (`GCL-0182`, Accounts Executive) — left **16 Oct 2026** | `directory` (`harshad.shaikh`) | **High — Leaver enabled:** Account is still `enabled = TRUE`. | Disable within **1 working day**. |
| **Harshad Shaikh** (`GCL-0182`, Accounts Executive) — left **16 Oct 2026** | `finance` (`GCL0182`) | **High — Leaver enabled:** Account is still `active = Y` with `ap_clerk\|payment_creator\|gl_viewer` roles. | Disable within **1 working day**. |
| **Harshad Shaikh** (`GCL-0182`, Accounts Executive) — left **16 Oct 2026** | `vpn` (`harshad.shaikh`) | **High — Leaver enabled:** Account is still `enabled = yes` (`staff`). | Disable within **1 working day**. |
| **Nikhil Ghorpade** (`GCL-0028`, Depot Supervisor) — left **14 Aug 2026** | `booking_console` (`nikhil.ghorpade@ghatpath.example`) | **High — Leaver enabled:** Account is still `status = Active` (`counter_supervisor;agent`). *(Directory already disabled.)* | Disable within **1 working day**. |
| **Pallavi Hiremath** (`GCL-0049`, Booking Agent) — left **30 Oct 2026** | `booking_console` (`pallavi.hiremath@ghatpath.example`) | **High — Leaver enabled (`Locked`):** Account is `status = Locked` (`agent;refund_initiator`), which policy treats as enabled because an admin can unlock it in seconds. | Disable within **1 working day**. |
| **Seema Pujari** (`CTR-04`, Contractor — Call centre agent, sponsor `GCL-0154`) — ended **31 Oct 2026** | `directory` (`ext.seema.pujari`) | **High — Expired contractor enabled:** Contract ended 31 Oct 2026, but directory account is still `enabled = TRUE`. *(Blank `employee_id`; matched by `work_email`.)* | Disable within **1 working day** and tell sponsor **Rajesh Mane (`GCL-0154`)**. |
| **Seema Pujari** (`CTR-04`, Contractor — Call centre agent, sponsor `GCL-0154`) — ended **31 Oct 2026** | `booking_console` (`ext.seema.pujari@ghatpath.example`) | **High — Expired contractor enabled:** Contract ended 31 Oct 2026, but Booking Console account is still `status = Active` (`agent`). | Disable within **1 working day** and tell sponsor **Rajesh Mane (`GCL-0154`)**. |
| **Kailas Sawant** (`CTR-12`, Contractor — IT vendor engineer, sponsor `GCL-0188`) — ended **15 Nov 2026** | `vpn` (`ext.kailas.sawant`) | **High — Expired contractor enabled:** Contract ended 15 Nov 2026, but VPN account is still `enabled = yes` (`vendor`). *(Directory already disabled.)* | Disable within **1 working day** and tell sponsor **Vishal Gaonkar (`GCL-0188`)**. |

*(Excluded boundary cases checked: `GCL-0060` Komal Salunkhe is a **rehire** with a newer `join_date` of 02 Feb 2026 (`Active`); `CTR-07` Smita Hegde's `access_end` is **30 Nov 2026** (still allowed today); `CTR-09` Anita Kamat's accounts are already disabled.)*

---

## 3. Message to the IT Team

> **Subject:** Urgent — Q3 User Access Review: Please disable Aarti Deshpande & Ashwini Ghorpade accounts today
>
> Hi IT team,
>
> Thanks for pulling the Q3 access review exports this morning! I've gone through all four systems against the HR roster and contractor list, and found **12 enabled accounts belonging to people who have left or whose contracts ended** (plus additional role, SoD, unmatched, service, and dormant findings in `findings.csv`).
>
> **Most urgent today:** Please escalate to the security lead immediately and disable the active accounts for two former employees who both show **post-exit activity**:
> - **Aarti Deshpande (`GCL-0181`, exited 14 Nov 2026)** — Her `vpn` and `directory` accounts are still enabled. Her VPN was used **twice after she left** (15 Nov at 00:35 IST and 21 Nov at 22:10 IST) from a new IP address (`192.0.2.201`), sending roughly **1.00 GB of data outbound**, and her directory account logged on 55 seconds after the second VPN session started.
> - **Ashwini Ghorpade (`GCL-0138`, exited 31 Oct 2026)** — Her `booking_console` account is still `Active` and logged in on **02 Nov 2026 at 10:12 IST**.
>
> Please **keep all logs** for both accounts and **do not contact** either former employee while the security lead looks into this.
>
> After those two, please disable the remaining leaver and expired contractor accounts within **1 working day** — starting with **Madhuri Gavade (`madhuri.gavade`, VPN `admin`)** and **Harshad Shaikh (`GCL0182`, `finance` `payment_creator` + `directory` + `vpn`)** — and let the sponsors know for Seema Pujari (`CTR-04`) and Kailas Sawant (`CTR-12`).
>
> Happy to walk through the full list (`findings.csv`, 48 findings total) and the escalation memo (`ESCALATION.md`) whenever you have a few minutes!
>
> Best,  
> Harshdeep

---

## 4. Full Review Deliverables

In addition to the summary above, this folder contains the complete review per `KIT-README.md` (the original kit instructions, preserved for reference):

| File | Description |
| --- | --- |
| [`findings.csv`](findings.csv) | All **48 findings** (3 Critical, 22 High, 12 Medium, 11 Low) in Section 9 format. |
| [`identity_map.csv`](identity_map.csv) | All **261 accounts** across all four exports mapped to HR/contractors, `non_person`, or `unmatched`. |
| [`ESCALATION.md`](ESCALATION.md) | Incident escalation memo for the security lead detailing the post-exit activity in IST. |
| [`ACCESS-REVIEW-REPORT.md`](ACCESS-REVIEW-REPORT.md) | Full ~2-page review report (count table, top 3 risks, role matrix flaws, data issues, method, limits). |
| [`run_review.py`](run_review.py) | Python script (standard library only) that reproduces `identity_map.csv` and `findings.csv`. |

---

## 5. How to Repeat This Review

Requires Python 3.9+ (standard library only):

```powershell
python run_review.py
python tools/check_findings.py findings.csv
```

### Output of `tools/check_findings.py findings.csv`

```text
PASS  file is UTF-8
PASS  header is exactly: finding_id,finding_type,rule_ref,system,account,person_id,evidence,severity,action
PASS  file has finding rows (48)
PASS  every row has 9 columns
PASS  every finding_id looks like F-001
PASS  finding_id values are unique
PASS  finding_type is one of the 9 codes
PASS  rule_ref matches the finding_type
PASS  severity matches the finding_type
PASS  system is one of the allowed names
PASS  SOD-4 rows use system booking_console+finance
PASS  every account exists in the export of that system (exact spelling)
PASS  every person_id exists in hr_roster.csv or contractors.csv
PASS  person_id is filled in where the policy needs it
PASS  no duplicate findings for the same rule and account
PASS  every row has evidence
PASS  every row has an action

Your counts by finding_type (for your report, not a score):
  LEAVER_ENABLED         9
  POST_EXIT_ACTIVITY     3
  CONTRACTOR_EXPIRED     3
  EXCESS_ROLE            8
  DORMANT                11
  UNMATCHED_ACCOUNT      4
  UNREGISTERED_SERVICE   3
  ORPHANED_OWNER         1
  SOD_CONFLICT           6

17 PASS, 0 FAIL
```
