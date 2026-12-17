import csv
import os
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import paramiko
import yaml

BASE_DIR = "/home/guardian_037"
INVENTORY_PATH = f"{BASE_DIR}/inventory.yaml"
DESIRED_PATH = f"{BASE_DIR}/desired_state.yaml"
PLAYBOOK = f"{BASE_DIR}/deploy_golden.yaml"
LOG_FILE = "/var/log/remote/_all.log"
CSV_LOG_PATH = f"{BASE_DIR}/monitoring_log_037.csv"
REPORT_PATH = f"{BASE_DIR}/incident_report_037.md"

DEVICE_ORDER = ["R1", "CORE", "S1", "S2", "S3", "S4", "S5"]
CSV_HEADERS = [
    "timestamp", "cycle", "device", "code", "item",
    "expected", "actual", "status", "action"
]
LOG_TRIGGERS = (
    "%SYS-5-CONFIG_I",
    "%SYS-6-LOGGINGHOST_STARTSTOP",
    "%PARSER-5-CFGLOG_LOGGEDCMD",
)

csv_lock = threading.Lock()
report_lock = threading.Lock()


def load_yaml(path):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def parse_inventory(inv):
    all_block = inv.get("all", {}) if isinstance(inv, dict) else {}
    global_vars = all_block.get("vars", {}) if isinstance(all_block.get("vars"), dict) else {}
    children = all_block.get("children", {}) if isinstance(all_block.get("children"), dict) else {}

    devices = {}
    for _, grp_cfg in children.items():
        if not isinstance(grp_cfg, dict):
            continue
        hosts_block = grp_cfg.get("hosts", {})
        if not isinstance(hosts_block, dict):
            continue
        for dev_name, dev_cfg in hosts_block.items():
            if not isinstance(dev_cfg, dict):
                continue
            merged = dict(global_vars)
            merged.update(dev_cfg)
            devices[str(dev_name)] = merged
    return devices


def append_csv_rows(rows):
    file_exists = os.path.exists(CSV_LOG_PATH) and os.path.getsize(CSV_LOG_PATH) > 0
    with csv_lock:
        with open(CSV_LOG_PATH, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(CSV_HEADERS)
            writer.writerows(rows)


def append_report(text):
    with report_lock:
        if not os.path.exists(REPORT_PATH):
            with open(REPORT_PATH, "w", encoding="utf-8") as rf:
                rf.write("# Guardian Incident Report - 037\n\n")
        with open(REPORT_PATH, "a", encoding="utf-8") as rf:
            rf.write(text + "\n")


def drain_shell(shell, wait_s=0.35):
    time.sleep(wait_s)
    buf = ""
    while shell.recv_ready():
        buf += shell.recv(65535).decode("utf-8", errors="ignore")
        time.sleep(0.05)
    return buf


def ssh_run_enable(cfg, command):
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(
        hostname=cfg["ansible_host"],
        username=cfg["ansible_user"],
        password=str(cfg["ansible_password"]),
        port=int(cfg.get("ansible_port", 22)),
        look_for_keys=False,
        allow_agent=False,
        timeout=10,
    )
    try:
        shell = client.invoke_shell()
        shell.settimeout(15)
        drain_shell(shell, 0.5)

        enable_pass = str(cfg.get("ansible_become_password") or cfg.get("ansible_password") or "")
        shell.send("enable\n")
        buf = drain_shell(shell, 0.5)
        if "password" in buf.lower() and enable_pass:
            shell.send(enable_pass + "\n")
            drain_shell(shell, 0.5)

        shell.send("terminal length 0\n")
        drain_shell(shell, 0.5)

        shell.send(command + "\n")
        output = ""
        last_recv = time.monotonic()
        deadline = time.monotonic() + 35.0

        while time.monotonic() < deadline:
            if shell.recv_ready():
                chunk = shell.recv(65535).decode("utf-8", errors="ignore")
                if chunk:
                    output += chunk
                    last_recv = time.monotonic()
            else:
                if output and (time.monotonic() - last_recv) >= 2.5:
                    break
                time.sleep(0.2)
        return output
    finally:
        client.close()


def check_device(name, cfg, desired):
    npm = str(desired.get("npm_xyz") or "037").strip()
    syslog_ip = str(desired.get("syslog_server") or "").strip()

    r_pol = desired.get("router_policy") if isinstance(desired.get("router_policy"), dict) else {}
    lo_cfg = r_pol.get("loopback") if isinstance(r_pol.get("loopback"), dict) else {}
    lo_name = str(lo_cfg.get("name") or f"Loopback{npm}").strip()
    lo_ip = str(lo_cfg.get("ip") or "").strip()
    lo_desc = str(lo_cfg.get("description") or "").strip()

    s_pol = desired.get("switch_policy") if isinstance(desired.get("switch_policy"), dict) else {}
    vlan_cfg = s_pol.get("critical vlan") or s_pol.get("critical_vlan") or {}
    vlan_id = str(vlan_cfg.get("id") or "").strip()
    vlan_name = str(vlan_cfg.get("name") or "").strip()

    expected_hostname = f"{name}-{npm}"
    results = []

    try:
        run_cfg = ssh_run_enable(cfg, "show running-config")
    except Exception as exc:
        return {
            "device": name,
            "unreachable": True,
            "error": str(exc),
            "checks": [],
        }

    # GS-01: Hostname
    act_host = None
    for line in run_cfg.splitlines():
        s = line.strip()
        if s.startswith("hostname "):
            act_host = s.split(None, 1)[1].strip()
            break

    if act_host == expected_hostname:
        results.append({
            "code": "GS-01",
            "item": "hostname",
            "expected": expected_hostname,
            "actual": expected_hostname,
            "status": "COMPLIANT",
        })
    else:
        results.append({
            "code": "GS-01",
            "item": "hostname",
            "expected": expected_hostname,
            "actual": f"renamed to {act_host}" if act_host else "missing",
            "status": "DRIFT",
        })

    # GS-02: Syslog
    exp_syslog = f"logging host {syslog_ip}" if syslog_ip else "logging host"
    has_syslog = bool(syslog_ip) and any(
        line.strip() == exp_syslog or line.strip().startswith(f"{exp_syslog} ")
        for line in run_cfg.splitlines()
    )
    results.append({
        "code": "GS-02",
        "item": "syslog",
        "expected": exp_syslog,
        "actual": "present" if has_syslog else "missing",
        "status": "COMPLIANT" if has_syslog else "DRIFT",
    })

    # GS-03: Loopback on R1
    if name == "R1" and lo_name:
        exp_lo = f"{lo_name} up, {lo_ip}/32, {lo_desc}"
        in_lo = False
        lo_lines = []
        for line in run_cfg.splitlines():
            if line.startswith(f"interface {lo_name}"):
                in_lo = True
                continue
            if in_lo:
                if line.startswith("interface ") or (line == "!" and lo_lines):
                    break
                lo_lines.append(line.strip())

        is_shutdown = any(l == "shutdown" for l in lo_lines)
        has_ip = any(lo_ip and lo_ip in l for l in lo_lines)
        act_desc = ""
        for l in lo_lines:
            if l.startswith("description "):
                act_desc = l[len("description "):].strip()
                break

        issues = []
        if not lo_lines:
            issues.append("missing")
        if is_shutdown:
            issues.append("shutdown")
        if lo_ip and not has_ip:
            issues.append("ip mismatch")
        if lo_desc and act_desc != lo_desc:
            issues.append(f"description '{act_desc or 'missing'}'")

        results.append({
            "code": "GS-03",
            "item": lo_name,
            "expected": exp_lo,
            "actual": exp_lo if not issues else ", ".join(issues),
            "status": "COMPLIANT" if not issues else "DRIFT",
        })

    # GS-04: Critical VLAN on CORE and S1-S5 + rogue VLAN 237 check for Variant B
    if name in ("CORE", "S1", "S2", "S3", "S4", "S5") and vlan_id and vlan_name:
        exp_vlan = f"VLAN {vlan_id} ({vlan_name})"
        found_vlan = False
        act_vlan_name = None
        rogue_vlan_found = False
        lines_run = run_cfg.splitlines()
        for idx, line in enumerate(lines_run):
            st_line = line.strip()
            if st_line == f"vlan {vlan_id}":
                found_vlan = True
                for nxt in lines_run[idx + 1:]:
                    st = nxt.strip()
                    if not st or st == "!" or st.startswith("vlan ") or not nxt.startswith(" "):
                        break
                    if st.startswith("name "):
                        act_vlan_name = st.split(None, 1)[1].strip()
                        break
            elif st_line == "vlan 237":
                rogue_vlan_found = True

        if not found_vlan:
            act_vlan = "missing"
            v_status = "DRIFT"
        elif act_vlan_name != vlan_name:
            act_vlan = f"renamed to {act_vlan_name or 'unnamed'}"
            v_status = "DRIFT"
        elif rogue_vlan_found:
            act_vlan = "unauthorized VLAN 237 present"
            v_status = "DRIFT"
        else:
            act_vlan = exp_vlan
            v_status = "COMPLIANT"

        results.append({
            "code": "GS-04",
            "item": f"VLAN {vlan_id}",
            "expected": exp_vlan,
            "actual": act_vlan,
            "status": v_status,
        })

    return {
        "device": name,
        "unreachable": False,
        "error": None,
        "checks": results,
    }


def poll_all(ordered_names, devices, desired):
    active = [(name, devices[name]) for name in ordered_names if name in devices]
    workers = max(1, len(active))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(lambda item: check_device(item[0], item[1], desired), active))


def run_ansible(hosts):
    cmd = [
        "ansible-playbook",
        "-i",
        INVENTORY_PATH,
        PLAYBOOK,
        "--limit",
        ",".join(hosts),
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        combined = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
        recap = combined.split("PLAY RECAP")[-1].strip() if "PLAY RECAP" in combined else combined.strip()
        return proc.returncode, recap, " ".join(cmd)
    except subprocess.TimeoutExpired as exc:
        return 124, f"TIMEOUT: {exc}", " ".join(cmd)


def watch_syslog_file(stop_event):
    while not stop_event.is_set() and not os.path.exists(LOG_FILE):
        time.sleep(1)
    if stop_event.is_set():
        return

    with open(LOG_FILE, "r", encoding="utf-8", errors="ignore") as f:
        f.seek(0, os.SEEK_END)
        while not stop_event.is_set():
            line = f.readline()
            if not line:
                time.sleep(0.5)
                continue
            clean = line.strip()
            if not clean:
                continue
            if any(token in clean for token in LOG_TRIGGERS):
                ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                print(f"[SYSLOG] {clean}")
                append_csv_rows([[ts, "syslog", "SYSLOG", "SYS-LOG", "syslog", "-", clean, "EVENT", "NONE"]])


def main():
    desired_init = load_yaml(DESIRED_PATH)
    g_init = desired_init.get("guardian") if isinstance(desired_init.get("guardian"), dict) else {}
    poll_interval = int(g_init.get("poll_interval") or 15)
    max_attempts = int(g_init.get("max_heal_attempts") or 3)

    stop_event = threading.Event()
    log_thread = threading.Thread(target=watch_syslog_file, args=(stop_event,), daemon=True)
    log_thread.start()

    print(f"[GUARDIAN-037] monitoring {', '.join(DEVICE_ORDER)} every {poll_interval}s + syslog {LOG_FILE}")

    cycle = 0
    incident_open = False
    incident_id = 0
    incident_start_epoch = None
    heal_attempts = 0
    escalated_reported = False
    drifted_keys_history = set()

    try:
        while True:
            cycle += 1
            t0 = time.monotonic()
            now_epoch = time.time()
            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{ts}] === cycle {cycle} ===")

            inv = load_yaml(INVENTORY_PATH)
            desired = load_yaml(DESIRED_PATH)
            devices = parse_inventory(inv)

            poll_results = poll_all(DEVICE_ORDER, devices, desired)
            polled = len(poll_results)

            drifted_devices = []
            any_unreachable = False
            pending_rows = []

            for res in poll_results:
                dname = res["device"]
                if res["unreachable"]:
                    any_unreachable = True
                    print(f"[UNREACHABLE] {dname}: {res['error']}")
                    pending_rows.append({
                        "timestamp": ts,
                        "cycle": cycle,
                        "device": dname,
                        "code": "ERR-SSH",
                        "item": "ssh_connection",
                        "expected": "reachable",
                        "actual": "unreachable",
                        "status": "UNREACHABLE",
                        "action": "NONE",
                    })
                    continue

                for chk in res["checks"]:
                    if chk["status"] == "DRIFT":
                        print(
                            f"[DRIFT]  {dname:<5} {chk['code']} {chk['item']}: "
                            f"expected {chk['expected']}, actual {chk['actual']}"
                        )
                        if dname not in drifted_devices:
                            drifted_devices.append(dname)
                    else:
                        print(f"[OK]     {dname:<5} {chk['code']} {chk['item']}")

                    pending_rows.append({
                        "timestamp": ts,
                        "cycle": cycle,
                        "device": dname,
                        "code": chk["code"],
                        "item": chk["item"],
                        "expected": chk["expected"],
                        "actual": chk["actual"],
                        "status": chk["status"],
                        "action": "NONE",
                    })

            current_drifted_keys = {
                (r["device"], r["code"]) for r in pending_rows if r["status"] == "DRIFT"
            }

            if current_drifted_keys:
                if not incident_open:
                    incident_open = True
                    incident_id += 1
                    incident_start_epoch = now_epoch
                    heal_attempts = 0
                    escalated_reported = False
                    drifted_keys_history = set()

                    table = [
                        f"## Incident #{incident_id} detected {ts}",
                        "",
                        "| Device | Code | Item | Expected | Actual |",
                        "| :--- | :--- | :--- | :--- | :--- |",
                    ]
                    for r in pending_rows:
                        if r["status"] == "DRIFT":
                            table.append(
                                f"| {r['device']} | {r['code']} | {r['item']} | {r['expected']} | {r['actual']} |"
                            )
                    append_report("\n".join(table) + "\n")

                drifted_keys_history |= current_drifted_keys

                if heal_attempts < max_attempts:
                    heal_attempts += 1
                    limit_str = ",".join(drifted_devices)
                    print(f"[AUTO-HEAL] attempt {heal_attempts}/{max_attempts}: {PLAYBOOK} --limit {limit_str}")
                    rc, recap, full_cmd = run_ansible(drifted_devices)
                    print(recap)
                    append_report(
                        f"### Remediation attempt {heal_attempts}\n"
                        f"`{full_cmd}` (exit {rc})\n\n"
                        f"```text\n{recap}\n```\n"
                    )
                    for r in pending_rows:
                        if r["status"] == "DRIFT":
                            r["action"] = "TRIGGER_ANSIBLE"
                else:
                    print("[ESCALATE] auto-heal limit reached, waiting for a human")
                    if not escalated_reported:
                        escalated_reported = True
                        append_report(
                            f"### Escalation ({ts})\n"
                            f"Still drifting after {max_attempts} remediation attempts.\n"
                        )
                    for r in pending_rows:
                        if r["status"] == "DRIFT":
                            r["action"] = "ESCALATE_HUMAN"
            else:
                if incident_open and not any_unreachable:
                    ttr = int(round(now_epoch - incident_start_epoch))
                    print(f"[RECOVERED] incident #{incident_id} closed, time to recover {ttr}s")
                    append_report(
                        f"### Verified recovered ({ts})\n"
                        f"Time to recover: {ttr} s after {heal_attempts} attempt(s).\n"
                    )
                    for r in pending_rows:
                        if (r["device"], r["code"]) in drifted_keys_history:
                            r["action"] = "VERIFIED_RECOVERED"

                    incident_open = False
                    incident_start_epoch = None
                    heal_attempts = 0
                    escalated_reported = False
                    drifted_keys_history = set()

            csv_batch = [
                [
                    r["timestamp"], r["cycle"], r["device"], r["code"], r["item"],
                    r["expected"], r["actual"], r["status"], r["action"]
                ]
                for r in pending_rows
            ]
            if csv_batch:
                append_csv_rows(csv_batch)

            elapsed = time.monotonic() - t0
            print(f"polled {polled} devices in {elapsed:.1f}s")

            time.sleep(max(1.0, poll_interval - elapsed))
    except KeyboardInterrupt:
        stop_event.set()
        print("\n[GUARDIAN-037] stopped.")


if __name__ == "__main__":
    main()
