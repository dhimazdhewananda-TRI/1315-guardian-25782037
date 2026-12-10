import csv

import os

import threading

import time

from datetime import datetime

import paramiko

import yaml


BASE_DIR = "/home/guardian_037"

INVENTORY_PATH = f"{BASE_DIR}/inventory.yaml"

DESIRED_PATH = f"{BASE_DIR}/desired_state.yaml"

LOG_FILE = "/var/log/remote/_all.log"

CSV_LOG_PATH = f"{BASE_DIR}/monitoring_log_037.csv"

DEVICE_ORDER = ["R1", "CORE", "S1", "S2", "S3", "S4", "S5"]

LOG_TRIGGERS = (

    "%SYS-5-CONFIG_I",

    "%SYS-6-LOGGINGHOST_STARTSTOP",

    "%PARSER-5-CFGLOG_LOGGEDCMD",

)


csv_lock = threading.Lock()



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

                writer.writerow(["timestamp", "cycle", "device", "status", "detail"])

            writer.writerows(rows)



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

        timeout=8,

    )

    try:

        shell = client.invoke_shell()

        shell.settimeout(10)

        time.sleep(0.5)

        shell.recv(65535)


        enable_pass = str(cfg.get("ansible_become_password") or cfg.get("ansible_password") or "")

        shell.send("enable\n")

        time.sleep(0.4)

        buf = shell.recv(65535).decode("utf-8", errors="ignore")

        if "password" in buf.lower() and enable_pass:

            shell.send(enable_pass + "\n")

            time.sleep(0.4)

            shell.recv(65535)


        shell.send("terminal length 0\n")

        time.sleep(0.3)

        shell.recv(65535)


        shell.send(command + "\n")

        output = ""

        deadline = time.monotonic() + 8.0

        while time.monotonic() < deadline:

            time.sleep(0.3)

            if shell.recv_ready():

                chunk = shell.recv(65535).decode("utf-8", errors="ignore")

                output += chunk

                if output.rstrip().endswith(("#", ">")):

                    break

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

    lines = []


    try:

        run_cfg = ssh_run_enable(cfg, "show running-config")

    except Exception as exc:

        return [("[ERR]", name, f"SSH/enable error ({exc})")]


    if f"hostname {expected_hostname}" in run_cfg:

        lines.append(("[OK]", name, f"GS-01 hostname ({expected_hostname})"))

    else:

        lines.append(("[DRIFT]", name, f"GS-01 hostname (expected {expected_hostname})"))


    if syslog_ip and f"logging host {syslog_ip}" in run_cfg:

        lines.append(("[OK]", name, "GS-02 syslog (present)"))

    else:

        lines.append(("[DRIFT]", name, f"GS-02 syslog (missing {syslog_ip})"))


    if name == "R1" and lo_name:

        lo_ok = (

            f"interface {lo_name}" in run_cfg

            and (not lo_ip or lo_ip in run_cfg)

            and (not lo_desc or lo_desc in run_cfg)

        )

        if lo_ok:

            lines.append(("[OK]", name, f"GS-03 {lo_name} (OK)"))

        else:

            lines.append(("[DRIFT]", name, f"GS-03 {lo_name} (DRIFT)"))


    if name in ("CORE", "S1", "S2", "S3", "S4", "S5") and vlan_id and vlan_name:

        vlan_ok = (f"vlan {vlan_id}" in run_cfg) and (f"name {vlan_name}" in run_cfg)

        if vlan_ok:

            lines.append(("[OK]", name, f"GS-04 VLAN {vlan_id} ({vlan_name})"))

        else:

            lines.append(("[DRIFT]", name, f"GS-04 VLAN {vlan_id} ({vlan_name})"))


    return lines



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

                append_csv_rows([[ts, "syslog", "SYSLOG", "[EVENT]", clean]])



def main():

    desired_init = load_yaml(DESIRED_PATH)

    g_init = desired_init.get("guardian") if isinstance(desired_init.get("guardian"), dict) else {}

    poll_interval = int(g_init.get("poll_interval") or 15)


    stop_event = threading.Event()

    log_thread = threading.Thread(target=watch_syslog_file, args=(stop_event,), daemon=True)

    log_thread.start()


    print(f"[GUARDIAN-037] monitoring {', '.join(DEVICE_ORDER)} every {poll_interval}s + syslog {LOG_FILE}")


    cycle = 0


    try:

        while True:

            cycle += 1

            t0 = time.monotonic()

            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            print(f"[{ts}] === cycle {cycle} ===")


            inv = load_yaml(INVENTORY_PATH)

            desired = load_yaml(DESIRED_PATH)

            devices = parse_inventory(inv)


            polled = 0

            csv_batch = []


            for dev in DEVICE_ORDER:

                if dev not in devices:

                    continue

                polled += 1

                dev_lines = check_device(dev, devices[dev], desired)

                for tag, dname, msg in dev_lines:

                    print(f"{tag:<7} {dname:<5} {msg}")

                    csv_batch.append([ts, cycle, dname, tag.strip("[]"), msg])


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
