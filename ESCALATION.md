# Incident Escalation Memo — Post-Exit Account Activity

**To:** Security Lead, IT Team — Ghatpath Coach Lines Pvt Ltd  
**From:** Harshdeep Kour Raina  
**Date:** 30 November 2026  
**Review date:** Monday 30 November 2026 (exports taken 09:00 IST)  
**Priority:** Critical — Immediate action required today

---

## Summary

The Q3 2026-27 User Access Review identified **3 Critical `POST_EXIT_ACTIVITY` findings (rule AR-2)** affecting **2 former employees** across 3 systems (`vpn`, `directory`, and `booking_console`). All 3 accounts remain enabled as of the 30 November 2026 09:00 IST export.

No motives are inferred in this memo; only recorded facts from the HR roster and system exports are reported.

---

## 1. Aarti Deshpande (`GCL-0181`) — Fleet Engineer (Former Employee)

- **Exit date (last allowed day):** 14 November 2026 (access allowed until `2026-11-14 23:59:59 IST`).
- **Affected findings:** `F-002` (`directory`), `F-003` (`vpn`); accounts also remain enabled (`F-010`, `F-013`).

### Recorded Post-Exit VPN Sessions (`exports/vpn_sessions.csv`)

| Session ID | Account | Start (UTC) | Start (IST) | End (IST) | Client IP | Bytes In | Bytes Out |
| --- | --- | --- | --- | --- | --- | ---: | ---: |
| `VS100227` | `aarti.deshpande` | `2026-11-14T19:05:33Z` | **15 Nov 2026 00:35:33 IST** | 15 Nov 2026 03:18:02 IST | `192.0.2.201` | 2,118,004 (2.1 MB) | **389,551,210 (389.6 MB)** |
| `VS100247` | `aarti.deshpande` | `2026-11-21T16:40:12Z` | **21 Nov 2026 22:10:12 IST** | 21 Nov 2026 23:32:40 IST | `192.0.2.201` | 1,004,877 (1.0 MB) | **612,904,335 (612.9 MB)** |

- **Total outbound data across post-exit sessions:** `1,002,455,545` bytes (**~1.00 GB / 956.0 MiB**).
- **Pre-exit baseline (for context):** Her three pre-exit VPN sessions (`VS100109`, `VS100167`, `VS100207`) all originated from `198.51.100.23` and transferred `41,220,118` bytes in / `2,331,902` bytes out (~2.3 MB out) each.
- **Additional factual IP observation:** The client IP `192.0.2.201` also appears on one other session in `vpn_sessions.csv`: `VS100264` (`vinayak.pujari`, IT Support Engineer `GCL-0133`, started `29 Nov 2026 11:05:13 IST`, `48,609,145` bytes in / `848,125` bytes out). Whether this reflects a shared network/NAT address, recycled ISP address, or something else requires log review by the security lead.

### Recorded Post-Exit Directory Logon (`exports/directory_accounts.csv`)

- **Account:** `aarti.deshpande` (`enabled = TRUE`)
- **Last logon (UTC):** `2026-11-21T16:41:07Z`
- **Last logon (IST):** **21 November 2026 22:11:07 IST** — 55 seconds after VPN session `VS100247` started.

---

## 2. Ashwini Ghorpade (`GCL-0138`) — Counter Clerk (Former Employee)

- **Exit date (last allowed day):** 31 October 2026 (access allowed until `2026-10-31 23:59:59 IST`).
- **Affected findings:** `F-001` (`booking_console`); account also remains `Active` (`F-007`).

### Recorded Post-Exit Booking Console Login (`exports/booking_console_users.csv`)

- **Account:** `ashwini.ghorpade@ghatpath.example` (`status = Active`, roles: `agent`)
- **Last login (IST):** **02 November 2026 10:12:00 IST** (2 days after exit date).
- **Note:** Her directory account (`ashwini.ghorpade`) is `enabled = FALSE` with last logon `26 Oct 2026 15:09:48 IST` (before exit), and she has no finance or VPN accounts.

---

## Boundary Case Checked and Excluded

- **Madhuri Gavade (`GCL-0037`) — `exit_date` 30 September 2026:** VPN session `VS100090` started at `2026-09-30T18:10:04Z` (**30 Sep 2026 23:40:04 IST**) and ended at `2026-09-30T19:05:30Z` (**01 Oct 2026 00:35:30 IST**). Under Section 2 of `policy/ACCESS-POLICY.md` (*"A session counts at its start time"*), this session started before `23:59:59 IST` on her exit date and is **not** classified as `POST_EXIT_ACTIVITY`. However, her VPN account (`madhuri.gavade`, group `admin`) is still enabled and **is** raised as `LEAVER_ENABLED` (`F-015`).

---

## Immediate Actions Required Today (Section 8)

For **both** `GCL-0181` (Aarti Deshpande) and `GCL-0138` (Ashwini Ghorpade):

1. **Escalate to the security lead today** as possible security incidents.
2. **Disable all of the person's accounts immediately** (`aarti.deshpande` in `directory` and `vpn`; `ashwini.ghorpade@ghatpath.example` in `booking_console`). Terminate any active sessions.
3. **Preserve all logs** (VPN gateway logs, directory authentication logs, firewall/proxy logs, Booking Console audit logs, and any file-access logs) before rotating or overwriting.
4. **Do not contact either former employee** while the security lead conducts the investigation.
5. For `GCL-0181`, check internal file/share/application access logs for `15 Nov 2026 00:35–03:18 IST` and `21 Nov 2026 22:10–23:32 IST` to determine what accounted for the ~1.00 GB outbound VPN transfer, and review why `192.0.2.201` appears on both `VS100227`/`VS100247` and `VS100264`.
6. For `GCL-0138`, review Booking Console transaction/refund/booking logs on `02 Nov 2026` from `10:12 IST` onward.
