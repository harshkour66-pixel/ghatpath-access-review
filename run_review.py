#!/usr/bin/env python3
"""Automated User Access Review for Ghatpath Coach Lines (Q3 2026-27).

Reads all CSV exports, HR records, and policy files from the kit directory,
generates:
  - identity_map.csv
  - findings.csv

Standard library only.
"""
from __future__ import annotations

import csv
import re
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent

IST = timezone(timedelta(hours=5, minutes=30))
REVIEW_DATE = date(2026, 11, 30)
DORMANT_CUTOFF_IST = datetime(2026, 9, 1, 0, 0, 0, tzinfo=IST)  # 2026-08-31 18:30:00 UTC
NEW_ACCOUNT_CUTOFF_DATE = date(2026, 10, 31)  # before 31 Oct 2026 = >30 days before review date

ACTIONS = {
    "POST_EXIT_ACTIVITY": "Escalate to the security lead today as a possible incident. Disable all of the person's accounts. Keep all logs. Do not contact the former employee.",
    "LEAVER_ENABLED": "Disable within 1 working day.",
    "CONTRACTOR_EXPIRED": "Disable within 1 working day and tell the sponsor.",
    "UNMATCHED_ACCOUNT": "Disable within 1 working day unless an owner is found and recorded.",
    "SOD_CONFLICT": "Remove one of the two roles, or record a signed exception with a compensating control.",
    "EXCESS_ROLE": "Remove the extra roles within 5 working days.",
    "UNREGISTERED_SERVICE": "Register with an owner within 5 working days, or disable. In finance, replace the shared login with named accounts.",
    "ORPHANED_OWNER": "Assign a new owner within 5 working days.",
    "DORMANT": "Ask the manager to confirm the need; disable if there is no reply in 10 working days.",
}

SEVERITIES = {
    "POST_EXIT_ACTIVITY": "Critical",
    "LEAVER_ENABLED": "High",
    "CONTRACTOR_EXPIRED": "High",
    "UNMATCHED_ACCOUNT": "High",
    "SOD_CONFLICT": "High",
    "EXCESS_ROLE": "Medium",
    "UNREGISTERED_SERVICE": "Medium",
    "ORPHANED_OWNER": "Medium",
    "DORMANT": "Low",
}


def read_csv(rel_path: str) -> list[dict[str, str]]:
    with open(ROOT / rel_path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def parse_hr_date(val: str) -> date | None:
    val = (val or "").strip()
    if not val:
        return None
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", val):
        return datetime.strptime(val, "%Y-%m-%d").date()
    if re.fullmatch(r"\d{2}-\d{2}-\d{4}", val):
        return datetime.strptime(val, "%d-%m-%Y").date()
    raise ValueError(f"Unrecognized HR date format: {val!r}")


def parse_utc_iso(val: str) -> datetime | None:
    val = (val or "").strip()
    if not val:
        return None
    return datetime.strptime(val, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def parse_finance_utc(val: str) -> datetime | None:
    val = (val or "").strip()
    if not val:
        return None
    return datetime.strptime(val, "%Y-%m-%d %H:%M:%S UTC").replace(tzinfo=timezone.utc)


def parse_booking_ist(val: str) -> datetime | None:
    val = (val or "").strip()
    if not val:
        return None
    return datetime.strptime(val, "%d/%m/%Y %H:%M").replace(tzinfo=IST)


def fmt_ist(dt: datetime) -> str:
    return dt.astimezone(IST).strftime("%d %b %Y %H:%M:%S IST")


def fmt_ist_short(dt: datetime) -> str:
    return dt.astimezone(IST).strftime("%d %b %Y %H:%M IST")


def normalize_name(name: str) -> str:
    s = (name or "").strip()
    if "," in s:
        parts = [p.strip() for p in s.split(",", 1)]
        s = f"{parts[1]} {parts[0]}"
    return " ".join(s.lower().split())


def norm_email(email: str) -> str:
    e = (email or "").strip().lower()
    if e.endswith("@ghatpathcoaches.example"):
        e = e[: -len("@ghatpathcoaches.example")] + "@ghatpath.example"
    return e


def split_roles(val: str, sep: str) -> set[str]:
    v = (val or "").strip()
    if not v or v.lower() == "none":
        return set()
    return {r.strip() for r in v.split(sep) if r.strip() and r.strip().lower() != "none"}


def end_of_day_ist(d: date) -> datetime:
    return datetime(d.year, d.month, d.day, 23, 59, 59, tzinfo=IST)


def main() -> None:
    # 1. Load HR roster (deduplicate by latest join_date)
    hr_raw = read_csv("hr/hr_roster.csv")
    hr_by_id: dict[str, list[dict]] = defaultdict(list)
    for row in hr_raw:
        eid = row["employee_id"].strip()
        row_parsed = dict(row)
        row_parsed["_join_date"] = parse_hr_date(row["join_date"])
        row_parsed["_exit_date"] = parse_hr_date(row["exit_date"])
        row_parsed["_title_changed_on"] = parse_hr_date(row["title_changed_on"])
        row_parsed["_norm_name"] = normalize_name(row["full_name"])
        row_parsed["_display_name"] = (
            normalize_name(row["full_name"]).title() if "," in row["full_name"] else " ".join(row["full_name"].strip().split())
        )
        row_parsed["_kind"] = "employee"
        hr_by_id[eid].append(row_parsed)

    employees: dict[str, dict] = {}
    for eid, rows in hr_by_id.items():
        rows.sort(key=lambda r: r["_join_date"])
        employees[eid] = rows[-1]
        if len(rows) > 1:
            print(f"[INFO] Duplicate HR ID {eid}: kept join_date={rows[-1]['_join_date']} status={rows[-1]['status']} (dropped {len(rows)-1} older row(s))")

    # 2. Load contractors
    contractors_raw = read_csv("hr/contractors.csv")
    contractors: dict[str, dict] = {}
    contractor_by_email: dict[str, str] = {}
    for row in contractors_raw:
        cid = row["contractor_id"].strip()
        row_parsed = dict(row)
        row_parsed["_access_start"] = parse_hr_date(row["access_start"])
        row_parsed["_access_end"] = parse_hr_date(row["access_end"])
        row_parsed["_norm_name"] = normalize_name(row["full_name"])
        row_parsed["_display_name"] = " ".join(row["full_name"].strip().split())
        row_parsed["_kind"] = "contractor"
        contractors[cid] = row_parsed
        contractor_by_email[row["work_email"].strip().lower()] = cid

    # Build combined people lookup
    people: dict[str, dict] = {}
    people.update(employees)
    people.update(contractors)

    name_to_ids: dict[str, list[str]] = defaultdict(list)
    for pid, p in people.items():
        name_to_ids[p["_norm_name"]].append(pid)

    def is_leaver(pid: str) -> bool:
        p = employees.get(pid)
        return bool(p and p["status"].strip() == "Left" and p["_exit_date"] and p["_exit_date"] <= REVIEW_DATE)

    def is_expired_contractor(pid: str) -> bool:
        c = contractors.get(pid)
        return bool(c and c["_access_end"] and c["_access_end"] < REVIEW_DATE)

    def get_role_title(pid: str) -> str:
        if pid in employees:
            return employees[pid]["job_title"].strip()
        return contractors[pid]["contractor_role"].strip()

    def get_person_start_date(pid: str) -> date:
        if pid in employees:
            return employees[pid]["_join_date"]
        return contractors[pid]["_access_start"]

    def get_person_end_date(pid: str) -> date | None:
        if pid in employees:
            return employees[pid]["_exit_date"]
        return contractors[pid]["_access_end"]

    # Print leavers & expired contractors summary
    leavers = sorted(eid for eid in employees if is_leaver(eid))
    expired_ctrs = sorted(cid for cid in contractors if is_expired_contractor(cid))
    print(f"[INFO] Employees (unique): {len(employees)} | Leavers: {len(leavers)}")
    print(f"[INFO] Contractors: {len(contractors)} | Expired: {len(expired_ctrs)} -> {expired_ctrs}")

    # 3. Load policy tables
    role_matrix_raw = read_csv("policy/role_matrix.csv")
    role_matrix: dict[str, dict[str, set[str]]] = {}
    for r in role_matrix_raw:
        jt = r["job_title"].strip()
        role_matrix[jt] = {
            "directory": split_roles(r["directory"], ";"),
            "booking_console": split_roles(r["booking_console"], ";"),
            "finance": split_roles(r["finance"], "|"),
            "vpn": split_roles(r["vpn"], ";"),
        }

    sod_rules = read_csv("policy/sod_rules.csv")
    svc_reg_raw = read_csv("policy/service_accounts_register.csv")
    svc_reg: dict[tuple[str, str], dict] = {}
    for r in svc_reg_raw:
        svc_reg[(r["system"].strip(), r["account"].strip().lower())] = r

    # 4. Load exports
    dir_rows = read_csv("exports/directory_accounts.csv")
    bc_rows = read_csv("exports/booking_console_users.csv")
    fin_rows = read_csv("exports/finance_users.csv")
    vpn_rows = read_csv("exports/vpn_accounts.csv")
    vpn_sess_rows = read_csv("exports/vpn_sessions.csv")

    vpn_sessions_by_user: dict[str, list[dict]] = defaultdict(list)
    for s in vpn_sess_rows:
        u = s["username"].strip().lower()
        sp = dict(s)
        sp["_start_utc"] = parse_utc_iso(s["start_utc"])
        sp["_end_utc"] = parse_utc_iso(s["end_utc"])
        vpn_sessions_by_user[u].append(sp)

    # 5. Match accounts to people (Section 6)
    identity_map: list[dict[str, str]] = []
    dir_by_email: dict[str, dict] = {}
    dir_by_username: dict[str, dict] = {}

    for r in dir_rows:
        acct = r["username"].strip()
        acct_type = r["account_type"].strip()
        eid = r["employee_id"].strip()
        email_l = r["email"].strip().lower()
        if acct_type != "user":
            pid, matched_by = "", "non_person"
        elif eid:
            if eid in people:
                pid, matched_by = eid, "employee_id"
            else:
                pid, matched_by = "", "unmatched"
        elif email_l in contractor_by_email:
            pid, matched_by = contractor_by_email[email_l], "contractor_email"
        else:
            nn = normalize_name(r["display_name"])
            cands = name_to_ids.get(nn, [])
            if len(cands) == 1:
                pid, matched_by = cands[0], "name"
            else:
                pid, matched_by = "", "unmatched"
        r["_pid"] = pid
        r["_matched_by"] = matched_by
        r["_enabled"] = r["enabled"].strip().upper() == "TRUE"
        r["_is_person"] = acct_type == "user"
        r["_created_utc"] = parse_utc_iso(r["created_utc"])
        r["_last_logon_utc"] = parse_utc_iso(r["last_logon_utc"])
        dir_by_email[norm_email(email_l)] = r
        dir_by_username[acct.lower()] = r
        identity_map.append({"system": "directory", "account": acct, "person_id": pid, "matched_by": matched_by})

    for r in bc_rows:
        acct = r["login_email"].strip()
        utype = r["user_type"].strip()
        ne = norm_email(acct)
        if utype != "staff":
            pid, matched_by = "", "non_person"
        elif ne in dir_by_email and dir_by_email[ne]["_pid"]:
            pid, matched_by = dir_by_email[ne]["_pid"], "directory_email"
        elif acct.lower() in contractor_by_email:
            pid, matched_by = contractor_by_email[acct.lower()], "contractor_email"
        else:
            pid, matched_by = "", "unmatched"
        r["_pid"] = pid
        r["_matched_by"] = matched_by
        r["_enabled"] = r["status"].strip() in ("Active", "Locked")
        r["_is_person"] = utype == "staff"
        r["_roles"] = split_roles(r["roles"], ";")
        r["_last_login_ist"] = parse_booking_ist(r["last_login_ist"])
        identity_map.append({"system": "booking_console", "account": acct, "person_id": pid, "matched_by": matched_by})

    for r in fin_rows:
        acct = r["user_code"].strip()
        ftype = r["type"].strip()
        if ftype != "named":
            pid, matched_by = "", "non_person"
        else:
            m = re.fullmatch(r"GCL(\d{4})", acct, re.IGNORECASE)
            if m:
                cand = f"GCL-{m.group(1)}"
                if cand in employees:
                    pid, matched_by = cand, "user_code"
                else:
                    pid, matched_by = "", "unmatched"
            else:
                pid, matched_by = "", "unmatched"
        r["_pid"] = pid
        r["_matched_by"] = matched_by
        r["_enabled"] = r["active"].strip().upper() == "Y"
        r["_is_person"] = ftype == "named"
        r["_roles"] = split_roles(r["roles"], "|")
        r["_last_login_utc"] = parse_finance_utc(r["last_login"])
        identity_map.append({"system": "finance", "account": acct, "person_id": pid, "matched_by": matched_by})

    for r in vpn_rows:
        acct = r["username"].strip()
        al = acct.lower()
        if al in dir_by_username and dir_by_username[al]["_pid"]:
            pid, matched_by = dir_by_username[al]["_pid"], "vpn_username"
        else:
            pid, matched_by = "", "unmatched"
        r["_pid"] = pid
        r["_matched_by"] = matched_by
        r["_enabled"] = r["enabled"].strip().lower() == "yes"
        r["_is_person"] = True
        r["_roles"] = split_roles(r["group"], ";")
        r["_created_on"] = parse_hr_date(r["created_on"])
        identity_map.append({"system": "vpn", "account": acct, "person_id": pid, "matched_by": matched_by})

    # Write identity_map.csv
    with open(ROOT / "identity_map.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["system", "account", "person_id", "matched_by"])
        w.writeheader()
        w.writerows(identity_map)

    # Check name collisions / unmatched info
    print("\n[INFO] Identity map summary:")
    mb_counts: dict[str, int] = defaultdict(int)
    for row in identity_map:
        mb_counts[row["matched_by"]] += 1
        if row["matched_by"] == "unmatched":
            print(f"  UNMATCHED: {row['system']} / {row['account']}")
    for k, v in sorted(mb_counts.items()):
        print(f"  {k}: {v}")

    # 6. Apply review rules
    findings: list[dict[str, str]] = []
    # Track accounts with AR-1 or AR-3, and people with AR-1 or AR-3 (for precedence)
    leaver_or_expired_accounts: set[tuple[str, str]] = set()
    leaver_or_expired_people: set[str] = set()

    def add_finding(ftype: str, rule_ref: str, system: str, account: str, person_id: str, evidence: str) -> None:
        findings.append({
            "finding_type": ftype,
            "rule_ref": rule_ref,
            "system": system,
            "account": account,
            "person_id": person_id,
            "evidence": evidence,
            "severity": SEVERITIES[ftype],
            "action": ACTIONS[ftype],
        })

    # Track enabled roles per person for SoD checks
    person_enabled_roles: dict[str, dict[str, list[tuple[str, str]]]] = defaultdict(lambda: defaultdict(list))
    # person_id -> system -> list of (account_name, role)

    # --- DIRECTORY ---
    for r in dir_rows:
        acct = r["username"].strip()
        pid = r["_pid"]
        enabled = r["_enabled"]
        if not r["_is_person"]:
            key = ("directory", acct.lower())
            if enabled and key not in svc_reg:
                add_finding(
                    "UNREGISTERED_SERVICE", "AR-7", "directory", acct, "",
                    f"Enabled service account '{acct}' (account_type={r['account_type']}) is not listed in service_accounts_register.csv."
                )
            continue

        if not pid:
            if enabled:
                last_log = fmt_ist_short(r["_last_logon_utc"]) if r["_last_logon_utc"] else "never"
                add_finding(
                    "UNMATCHED_ACCOUNT", "AR-6", "directory", acct, "",
                    f"Enabled directory user '{acct}' (display_name='{r['display_name']}', blank employee_id) cannot be matched to any employee or contractor; last logon {last_log}."
                )
            continue

        # Check AR-2 (even if disabled!)
        if is_leaver(pid):
            ed = employees[pid]["_exit_date"]
            if r["_last_logon_utc"] and r["_last_logon_utc"] > end_of_day_ist(ed):
                add_finding(
                    "POST_EXIT_ACTIVITY", "AR-2", "directory", acct, pid,
                    f"Leaver {employees[pid]['_display_name']} ({pid}) exited on {ed.strftime('%d %b %Y')}, but directory last logon was {fmt_ist(r['_last_logon_utc'])} (account enabled={r['enabled']})."
                )
            if enabled:
                leaver_or_expired_accounts.add(("directory", acct.lower()))
                leaver_or_expired_people.add(pid)
                add_finding(
                    "LEAVER_ENABLED", "AR-1", "directory", acct, pid,
                    f"{employees[pid]['_display_name']} ({pid}) left on {ed.strftime('%d %b %Y')}, but directory account '{acct}' is still enabled (last logon {fmt_ist_short(r['_last_logon_utc']) if r['_last_logon_utc'] else 'never'})."
                )
                continue
        elif is_expired_contractor(pid):
            ae = contractors[pid]["_access_end"]
            if r["_last_logon_utc"] and r["_last_logon_utc"] > end_of_day_ist(ae):
                add_finding(
                    "POST_EXIT_ACTIVITY", "AR-2", "directory", acct, pid,
                    f"Expired contractor {contractors[pid]['_display_name']} ({pid}) had access_end {ae.strftime('%d %b %Y')}, but directory last logon was {fmt_ist(r['_last_logon_utc'])} (account enabled={r['enabled']})."
                )
            if enabled:
                leaver_or_expired_accounts.add(("directory", acct.lower()))
                leaver_or_expired_people.add(pid)
                add_finding(
                    "CONTRACTOR_EXPIRED", "AR-3", "directory", acct, pid,
                    f"Contractor {contractors[pid]['_display_name']} ({pid}, sponsor {contractors[pid]['sponsor_employee_id']}) access ended {ae.strftime('%d %b %Y')}, but directory account '{acct}' is still enabled."
                )
                continue

        if not enabled:
            continue

        # Check AR-5 DORMANT
        ll = r["_last_logon_utc"]
        cr_ist = r["_created_utc"].astimezone(IST).date() if r["_created_utc"] else None
        if ll is None:
            if cr_ist and cr_ist < NEW_ACCOUNT_CUTOFF_DATE:
                add_finding(
                    "DORMANT", "AR-5", "directory", acct, pid,
                    f"Account '{acct}' ({people[pid]['_display_name']}, {pid}) has never logged on and was created on {cr_ist.strftime('%d %b %Y')} (more than 30 days before 30 Nov 2026)."
                )
        elif ll < DORMANT_CUTOFF_IST:
            add_finding(
                "DORMANT", "AR-5", "directory", acct, pid,
                f"Account '{acct}' ({people[pid]['_display_name']}, {pid}) last logged on {fmt_ist(ll)}, before the 90-day cutoff of 01 Sep 2026 00:00 IST."
            )

    # --- BOOKING CONSOLE ---
    for r in bc_rows:
        acct = r["login_email"].strip()
        pid = r["_pid"]
        enabled = r["_enabled"]
        if not r["_is_person"]:
            key = ("booking_console", acct.lower())
            if enabled and key not in svc_reg:
                add_finding(
                    "UNREGISTERED_SERVICE", "AR-7", "booking_console", acct, "",
                    f"Enabled non-person Booking Console account '{acct}' (user_type={r['user_type']}, roles={r['roles']}) is not listed in service_accounts_register.csv."
                )
            continue

        if not pid:
            if enabled:
                last_log = fmt_ist_short(r["_last_login_ist"]) if r["_last_login_ist"] else "never"
                add_finding(
                    "UNMATCHED_ACCOUNT", "AR-6", "booking_console", acct, "",
                    f"Enabled Booking Console staff account '{acct}' (full_name='{r['full_name']}', roles={r['roles']}) cannot be matched to any employee or contractor; last login {last_log}."
                )
            continue

        if is_leaver(pid):
            ed = employees[pid]["_exit_date"]
            if r["_last_login_ist"] and r["_last_login_ist"] > end_of_day_ist(ed):
                add_finding(
                    "POST_EXIT_ACTIVITY", "AR-2", "booking_console", acct, pid,
                    f"Leaver {employees[pid]['_display_name']} ({pid}) exited on {ed.strftime('%d %b %Y')}, but Booking Console last login was {fmt_ist(r['_last_login_ist'])} (status={r['status']})."
                )
            if enabled:
                leaver_or_expired_accounts.add(("booking_console", acct.lower()))
                leaver_or_expired_people.add(pid)
                add_finding(
                    "LEAVER_ENABLED", "AR-1", "booking_console", acct, pid,
                    f"{employees[pid]['_display_name']} ({pid}) left on {ed.strftime('%d %b %Y')}, but Booking Console account '{acct}' has status={r['status']} (counts as enabled; roles: {r['roles']})."
                )
                continue
        elif is_expired_contractor(pid):
            ae = contractors[pid]["_access_end"]
            if r["_last_login_ist"] and r["_last_login_ist"] > end_of_day_ist(ae):
                add_finding(
                    "POST_EXIT_ACTIVITY", "AR-2", "booking_console", acct, pid,
                    f"Expired contractor {contractors[pid]['_display_name']} ({pid}) had access_end {ae.strftime('%d %b %Y')}, but Booking Console last login was {fmt_ist(r['_last_login_ist'])} (status={r['status']})."
                )
            if enabled:
                leaver_or_expired_accounts.add(("booking_console", acct.lower()))
                leaver_or_expired_people.add(pid)
                add_finding(
                    "CONTRACTOR_EXPIRED", "AR-3", "booking_console", acct, pid,
                    f"Contractor {contractors[pid]['_display_name']} ({pid}, sponsor {contractors[pid]['sponsor_employee_id']}) access ended {ae.strftime('%d %b %Y')}, but Booking Console account '{acct}' has status={r['status']} (roles: {r['roles']})."
                )
                continue

        if not enabled:
            continue

        # Record roles for SoD
        for role in r["_roles"]:
            person_enabled_roles[pid]["booking_console"].append((acct, role))

        # Check AR-4 EXCESS_ROLE
        jt = get_role_title(pid)
        allowed = role_matrix[jt]["booking_console"]
        excess = sorted(r["_roles"] - allowed)
        if not allowed:
            add_finding(
                "EXCESS_ROLE", "AR-4", "booking_console", acct, pid,
                f"{people[pid]['_display_name']} ({pid}, {jt}) should have no Booking Console access per role matrix, but holds enabled roles: {', '.join(sorted(r['_roles']))}."
            )
        elif excess:
            add_finding(
                "EXCESS_ROLE", "AR-4", "booking_console", acct, pid,
                f"{people[pid]['_display_name']} ({pid}, {jt}) holds extra Booking Console role(s) not in role matrix: {', '.join(excess)} (allowed: {', '.join(sorted(allowed))})."
            )

        # Check AR-5 DORMANT
        ll = r["_last_login_ist"]
        start_d = get_person_start_date(pid)
        if ll is None:
            if start_d < NEW_ACCOUNT_CUTOFF_DATE:
                add_finding(
                    "DORMANT", "AR-5", "booking_console", acct, pid,
                    f"Account '{acct}' ({people[pid]['_display_name']}, {pid}) has never logged in; person started {start_d.strftime('%d %b %Y')} (more than 30 days before 30 Nov 2026)."
                )
        elif ll < DORMANT_CUTOFF_IST:
            add_finding(
                "DORMANT", "AR-5", "booking_console", acct, pid,
                f"Account '{acct}' ({people[pid]['_display_name']}, {pid}, status={r['status']}) last logged in {fmt_ist_short(ll)}, before 01 Sep 2026 00:00 IST."
            )

    # --- FINANCE ---
    for r in fin_rows:
        acct = r["user_code"].strip()
        pid = r["_pid"]
        enabled = r["_enabled"]
        if not r["_is_person"]:
            key = ("finance", acct.lower())
            if enabled and r["type"].strip() == "shared":
                add_finding(
                    "UNREGISTERED_SERVICE", "AR-7", "finance", acct, "",
                    f"Enabled shared login '{acct}' ({r['name']}, roles={r['roles']}) is present in finance; shared logins are never allowed in finance."
                )
            elif enabled and key not in svc_reg:
                add_finding(
                    "UNREGISTERED_SERVICE", "AR-7", "finance", acct, "",
                    f"Enabled non-person finance account '{acct}' (type={r['type']}) is not listed in service_accounts_register.csv."
                )
            continue

        if not pid:
            if enabled:
                last_log = fmt_ist_short(r["_last_login_utc"]) if r["_last_login_utc"] else "never"
                add_finding(
                    "UNMATCHED_ACCOUNT", "AR-6", "finance", acct, "",
                    f"Enabled finance named account '{acct}' (name='{r['name']}', roles={r['roles']}) cannot be matched to any HR employee; last login {last_log}."
                )
            continue

        if is_leaver(pid):
            ed = employees[pid]["_exit_date"]
            if r["_last_login_utc"] and r["_last_login_utc"] > end_of_day_ist(ed):
                add_finding(
                    "POST_EXIT_ACTIVITY", "AR-2", "finance", acct, pid,
                    f"Leaver {employees[pid]['_display_name']} ({pid}) exited on {ed.strftime('%d %b %Y')}, but finance last login was {fmt_ist(r['_last_login_utc'])} (active={r['active']})."
                )
            if enabled:
                leaver_or_expired_accounts.add(("finance", acct.lower()))
                leaver_or_expired_people.add(pid)
                add_finding(
                    "LEAVER_ENABLED", "AR-1", "finance", acct, pid,
                    f"{employees[pid]['_display_name']} ({pid}) left on {ed.strftime('%d %b %Y')}, but finance account '{acct}' is still active (roles: {r['roles']}, last login {fmt_ist_short(r['_last_login_utc']) if r['_last_login_utc'] else 'never'})."
                )
                continue

        if not enabled:
            continue

        # Record roles for SoD
        for role in r["_roles"]:
            person_enabled_roles[pid]["finance"].append((acct, role))

        # Check AR-4 EXCESS_ROLE
        jt = get_role_title(pid)
        allowed = role_matrix[jt]["finance"]
        excess = sorted(r["_roles"] - allowed)
        if not allowed:
            add_finding(
                "EXCESS_ROLE", "AR-4", "finance", acct, pid,
                f"{people[pid]['_display_name']} ({pid}, {jt}) should have no Finance access per role matrix, but holds active roles: {', '.join(sorted(r['_roles']))}."
            )
        elif excess:
            add_finding(
                "EXCESS_ROLE", "AR-4", "finance", acct, pid,
                f"{people[pid]['_display_name']} ({pid}, {jt}) holds extra Finance role(s) not in role matrix: {', '.join(excess)} (allowed: {', '.join(sorted(allowed))})."
            )

        # Check AR-5 DORMANT
        ll = r["_last_login_utc"]
        start_d = get_person_start_date(pid)
        if ll is None:
            if start_d < NEW_ACCOUNT_CUTOFF_DATE:
                add_finding(
                    "DORMANT", "AR-5", "finance", acct, pid,
                    f"Finance account '{acct}' ({people[pid]['_display_name']}, {pid}) has never logged in; employee joined {start_d.strftime('%d %b %Y')}."
                )
        elif ll < DORMANT_CUTOFF_IST:
            add_finding(
                "DORMANT", "AR-5", "finance", acct, pid,
                f"Finance account '{acct}' ({people[pid]['_display_name']}, {pid}) last logged in {fmt_ist(ll)}, before 01 Sep 2026 00:00 IST."
            )

    # --- VPN ---
    for r in vpn_rows:
        acct = r["username"].strip()
        pid = r["_pid"]
        enabled = r["_enabled"]
        sessions = vpn_sessions_by_user.get(acct.lower(), [])
        sessions.sort(key=lambda s: s["_start_utc"])

        if not pid:
            if enabled:
                last_s = fmt_ist_short(sessions[-1]["_start_utc"]) if sessions else "none in last 90 days"
                add_finding(
                    "UNMATCHED_ACCOUNT", "AR-6", "vpn", acct, "",
                    f"Enabled VPN account '{acct}' (group={r['group']}, created_on={r['created_on']}) has no matching directory username and cannot be matched to one person; latest session {last_s}."
                )
            continue

        if is_leaver(pid):
            ed = employees[pid]["_exit_date"]
            post = [s for s in sessions if s["_start_utc"] > end_of_day_ist(ed)]
            if post:
                parts = [
                    f"{s['session_id']} started {fmt_ist(s['_start_utc'])} (IP {s['client_ip']}, out {int(s['bytes_out']):,} bytes)"
                    for s in post
                ]
                add_finding(
                    "POST_EXIT_ACTIVITY", "AR-2", "vpn", acct, pid,
                    f"Leaver {employees[pid]['_display_name']} ({pid}) exited on {ed.strftime('%d %b %Y')}, but {len(post)} VPN session(s) started after exit: {'; '.join(parts)}."
                )
            if enabled:
                leaver_or_expired_accounts.add(("vpn", acct.lower()))
                leaver_or_expired_people.add(pid)
                add_finding(
                    "LEAVER_ENABLED", "AR-1", "vpn", acct, pid,
                    f"{employees[pid]['_display_name']} ({pid}) left on {ed.strftime('%d %b %Y')}, but VPN account '{acct}' (group={r['group']}) is still enabled."
                )
                continue
        elif is_expired_contractor(pid):
            ae = contractors[pid]["_access_end"]
            post = [s for s in sessions if s["_start_utc"] > end_of_day_ist(ae)]
            if post:
                parts = [
                    f"{s['session_id']} started {fmt_ist(s['_start_utc'])} (IP {s['client_ip']}, out {int(s['bytes_out']):,} bytes)"
                    for s in post
                ]
                add_finding(
                    "POST_EXIT_ACTIVITY", "AR-2", "vpn", acct, pid,
                    f"Expired contractor {contractors[pid]['_display_name']} ({pid}) had access_end {ae.strftime('%d %b %Y')}, but {len(post)} VPN session(s) started after expiry: {'; '.join(parts)}."
                )
            if enabled:
                leaver_or_expired_accounts.add(("vpn", acct.lower()))
                leaver_or_expired_people.add(pid)
                add_finding(
                    "CONTRACTOR_EXPIRED", "AR-3", "vpn", acct, pid,
                    f"Contractor {contractors[pid]['_display_name']} ({pid}, sponsor {contractors[pid]['sponsor_employee_id']}) access ended {ae.strftime('%d %b %Y')}, but VPN account '{acct}' (group={r['group']}) is still enabled."
                )
                continue

        if not enabled:
            continue

        # Check AR-4 EXCESS_ROLE
        jt = get_role_title(pid)
        allowed = role_matrix[jt]["vpn"]
        excess = sorted(r["_roles"] - allowed)
        if not allowed:
            add_finding(
                "EXCESS_ROLE", "AR-4", "vpn", acct, pid,
                f"{people[pid]['_display_name']} ({pid}, {jt}) should have no VPN access per role matrix, but holds enabled VPN group: {', '.join(sorted(r['_roles']))}."
            )
        elif excess:
            add_finding(
                "EXCESS_ROLE", "AR-4", "vpn", acct, pid,
                f"{people[pid]['_display_name']} ({pid}, {jt}) holds extra VPN group(s) not in role matrix: {', '.join(excess)} (allowed: {', '.join(sorted(allowed))})."
            )

        # Check AR-5 DORMANT
        if not sessions:
            add_finding(
                "DORMANT", "AR-5", "vpn", acct, pid,
                f"VPN account '{acct}' ({people[pid]['_display_name']}, {pid}) has no sessions in vpn_sessions.csv since 01 Sep 2026 00:00 IST (created {r['created_on']})."
            )

    # --- AR-8 ORPHANED_OWNER ---
    for r in svc_reg_raw:
        sys_name = r["system"].strip()
        acct = r["account"].strip()
        owner_id = r["owner_employee_id"].strip()
        if owner_id not in employees:
            add_finding(
                "ORPHANED_OWNER", "AR-8", sys_name, acct, owner_id,
                f"Registered {r['account_kind']} account '{acct}' owner '{owner_id}' does not exist in hr_roster.csv."
            )
        elif is_leaver(owner_id):
            ed = employees[owner_id]["_exit_date"]
            add_finding(
                "ORPHANED_OWNER", "AR-8", sys_name, acct, owner_id,
                f"Registered {r['account_kind']} account '{acct}' is owned by {employees[owner_id]['_display_name']} ({owner_id}), who left on {ed.strftime('%d %b %Y')}."
            )

    # --- SOD-1 .. SOD-4 ---
    for pid, sys_roles in sorted(person_enabled_roles.items()):
        if pid in leaver_or_expired_people:
            # Precedence rule: do not raise SoD for leavers/expired contractors
            continue
        for rule in sod_rules:
            rid = rule["rule_id"].strip()
            sa, ra = rule["system_a"].strip(), rule["role_a"].strip()
            sb, rb = rule["system_b"].strip(), rule["role_b"].strip()
            accts_a = [a for a, role in sys_roles.get(sa, []) if role == ra]
            accts_b = [a for a, role in sys_roles.get(sb, []) if role == rb]
            if accts_a and accts_b:
                if sa == sb:
                    sys_out = sa
                    acct_out = accts_a[0]
                    ev = f"{people[pid]['_display_name']} ({pid}, {get_role_title(pid)}) holds both {ra} and {rb} on enabled {sa} account '{acct_out}'."
                else:
                    sys_out = f"{sa}+{sb}"
                    acct_out = f"{accts_a[0]}; {accts_b[0]}"
                    ev = f"{people[pid]['_display_name']} ({pid}, {get_role_title(pid)}) holds {ra} on enabled {sa} account '{accts_a[0]}' and {rb} on enabled {sb} account '{accts_b[0]}'."
                add_finding("SOD_CONFLICT", rid, sys_out, acct_out, pid, ev)

    # Sort findings by severity then type then system then account
    sev_rank = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
    findings.sort(key=lambda f: (sev_rank[f["severity"]], f["finding_type"], f["rule_ref"], f["system"], f["account"].lower()))

    # Assign IDs and write findings.csv
    fieldnames = ["finding_id", "finding_type", "rule_ref", "system", "account", "person_id", "evidence", "severity", "action"]
    with open(ROOT / "findings.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for idx, row in enumerate(findings, start=1):
            row_out = {"finding_id": f"F-{idx:03d}"}
            row_out.update(row)
            w.writerow(row_out)

    print(f"\n[INFO] Total findings written: {len(findings)}")
    by_type = defaultdict(int)
    by_sys = defaultdict(int)
    for f in findings:
        by_type[f["finding_type"]] += 1
        by_sys[f["system"]] += 1
    for t, c in sorted(by_type.items()):
        print(f"  {t:<22} {c}")
    print("\n[INFO] By system:")
    for s, c in sorted(by_sys.items()):
        print(f"  {s:<25} {c}")


if __name__ == "__main__":
    main()
