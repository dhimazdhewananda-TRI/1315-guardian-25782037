# Guardian Incident Report - 037

## Incident #1 detected 2026-12-17 00:34:41

| Device | Code | Item | Expected | Actual |
| :--- | :--- | :--- | :--- | :--- |
| R1 | GS-03 | Loopback37 | Loopback37 up, 10.37.37.1/32, PROTECTED_BY_GUARDIAN_037 | description 'HACKED_037' |
| S2 | GS-01 | hostname | S2-037 | renamed to ROGUE037 |
| S5 | GS-04 | VLAN 537 | VLAN 537 (GUARDIAN_037) | unauthorized VLAN 237 present |

### Remediation attempt 1
`ansible-playbook -i /home/guardian_037/inventory.yaml /home/guardian_037/deploy_golden.yaml --limit R1,S2,S5` (exit 0)

```text
*********************************************************************
R1                         : ok=3    changed=1    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   
S2                         : ok=4    changed=1    unreachable=0    failed=0    skipped=3    rescued=0    ignored=0   
S5                         : ok=6    changed=1    unreachable=0    failed=0    skipped=1    rescued=0    ignored=0   


[WARNING]: Collection cisco.ios does not support Ansible version 2.13.13
[WARNING]: Collection ansible.netcommon does not support Ansible version
2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: ansible-pylibssh not installed, falling back to paramiko
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: To ensure idempotency and correct diff the input configuration lines
should be similar to how they appear if present in the running configuration on
device
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: ansible-pylibssh not installed, falling back to paramiko
[WARNING]: ansible-pylibssh not installed, falling back to paramiko
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
```

### Verified recovered (2026-12-17 00:35:24)
Time to recover: 43 s after 1 attempt(s).

## Incident #1 detected 2026-12-17 01:06:40

| Device | Code | Item | Expected | Actual |
| :--- | :--- | :--- | :--- | :--- |
| R1 | GS-03 | Loopback37 | Loopback37 up, 10.37.37.1/32, PROTECTED_BY_GUARDIAN_037 | description 'HACKED_037' |
| S2 | GS-01 | hostname | S2-037 | renamed to ROGUE037 |
| S5 | GS-04 | VLAN 537 | VLAN 537 (GUARDIAN_037) | unauthorized VLAN 237 present |

### Remediation attempt 1
`ansible-playbook -i /home/guardian_037/inventory.yaml /home/guardian_037/deploy_golden.yaml --limit R1,S2,S5` (exit 0)

```text
*********************************************************************
R1                         : ok=3    changed=1    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   
S2                         : ok=4    changed=1    unreachable=0    failed=0    skipped=3    rescued=0    ignored=0   
S5                         : ok=6    changed=1    unreachable=0    failed=0    skipped=1    rescued=0    ignored=0   


[WARNING]: Collection cisco.ios does not support Ansible version 2.13.13
[WARNING]: Collection ansible.netcommon does not support Ansible version
2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: ansible-pylibssh not installed, falling back to paramiko
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: To ensure idempotency and correct diff the input configuration lines
should be similar to how they appear if present in the running configuration on
device
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: ansible-pylibssh not installed, falling back to paramiko
[WARNING]: ansible-pylibssh not installed, falling back to paramiko
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
```

### Verified recovered (2026-12-17 01:07:22)
Time to recover: 42 s after 1 attempt(s).

## Incident #1 detected 2026-12-17 01:16:25

| Device | Code | Item | Expected | Actual |
| :--- | :--- | :--- | :--- | :--- |
| S5 | GS-04 | VLAN 537 | VLAN 537 (GUARDIAN_037) | unauthorized VLAN 237 present |

### Remediation attempt 1
`ansible-playbook -i /home/guardian_037/inventory.yaml /home/guardian_037/deploy_golden.yaml --limit S5` (exit 0)

```text
*********************************************************************
S5                         : ok=6    changed=1    unreachable=0    failed=0    skipped=1    rescued=0    ignored=0   


[WARNING]: Collection cisco.ios does not support Ansible version 2.13.13
[WARNING]: Collection ansible.netcommon does not support Ansible version
2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: ansible-pylibssh not installed, falling back to paramiko
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: To ensure idempotency and correct diff the input configuration lines
should be similar to how they appear if present in the running configuration on
device
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
```

### Verified recovered (2026-12-17 01:16:50)
Time to recover: 25 s after 1 attempt(s).

## Incident #1 detected 2026-12-17 01:29:48

| Device | Code | Item | Expected | Actual |
| :--- | :--- | :--- | :--- | :--- |
| R1 | GS-01 | hostname | R1-037 | renamed to HACKED_R1_037 |

### Remediation attempt 1
`ansible-playbook -i /home/guardian_037/inventory.yaml /home/guardian_037/deploy_golden.yaml --limit R1` (exit 0)

```text
*********************************************************************
R1                         : ok=2    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   


[WARNING]: Collection cisco.ios does not support Ansible version 2.13.13
[WARNING]: Collection ansible.netcommon does not support Ansible version
2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: ansible-pylibssh not installed, falling back to paramiko
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
```

### Remediation attempt 2
`ansible-playbook -i /home/guardian_037/inventory.yaml /home/guardian_037/deploy_golden.yaml --limit R1` (exit 0)

```text
*********************************************************************
R1                         : ok=2    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   


[WARNING]: Collection cisco.ios does not support Ansible version 2.13.13
[WARNING]: Collection ansible.netcommon does not support Ansible version
2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: ansible-pylibssh not installed, falling back to paramiko
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
```

### Remediation attempt 3
`ansible-playbook -i /home/guardian_037/inventory.yaml /home/guardian_037/deploy_golden.yaml --limit R1` (exit 0)

```text
*********************************************************************
R1                         : ok=2    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   


[WARNING]: Collection cisco.ios does not support Ansible version 2.13.13
[WARNING]: Collection ansible.netcommon does not support Ansible version
2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: ansible-pylibssh not installed, falling back to paramiko
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
```

### Escalation (2026-12-17 01:30:37)
Still drifting after 3 remediation attempts.

## Incident #1 detected 2026-12-17 07:03:31

| Device | Code | Item | Expected | Actual |
| :--- | :--- | :--- | :--- | :--- |
| R1 | GS-03 | Loopback37 | Loopback37 up, 10.37.37.1/32, PROTECTED_BY_GUARDIAN_037 | description 'HACKED_037' |

### Remediation attempt 1
`ansible-playbook -i /home/guardian_037/inventory.yaml /home/guardian_037/deploy_golden.yaml --limit R1` (exit 0)

```text
*********************************************************************
R1                         : ok=3    changed=1    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   


[WARNING]: Collection cisco.ios does not support Ansible version 2.13.13
[WARNING]: Collection ansible.netcommon does not support Ansible version
2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: ansible-pylibssh not installed, falling back to paramiko
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: To ensure idempotency and correct diff the input configuration lines
should be similar to how they appear if present in the running configuration on
device
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
```

### Remediation attempt 2
`ansible-playbook -i /home/guardian_037/inventory.yaml /home/guardian_037/deploy_golden.yaml --limit S2` (exit 0)

```text
*********************************************************************
S2                         : ok=4    changed=1    unreachable=0    failed=0    skipped=3    rescued=0    ignored=0   


[WARNING]: Collection cisco.ios does not support Ansible version 2.13.13
[WARNING]: Collection ansible.netcommon does not support Ansible version
2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: ansible-pylibssh not installed, falling back to paramiko
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: To ensure idempotency and correct diff the input configuration lines
should be similar to how they appear if present in the running configuration on
device
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
```

### Verified recovered (2026-12-17 07:04:38)
Time to recover: 66 s after 2 attempt(s).

## Incident #1 detected 2026-12-17 07:10:28

| Device | Code | Item | Expected | Actual |
| :--- | :--- | :--- | :--- | :--- |
| R1 | GS-03 | Loopback37 | Loopback37 up, 10.37.37.1/32, PROTECTED_BY_GUARDIAN_037 | description 'HACKED_037' |

### Remediation attempt 1
`ansible-playbook -i /home/guardian_037/inventory.yaml /home/guardian_037/deploy_golden.yaml --limit R1` (exit 0)

```text
*********************************************************************
R1                         : ok=3    changed=1    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   


[WARNING]: Collection cisco.ios does not support Ansible version 2.13.13
[WARNING]: Collection ansible.netcommon does not support Ansible version
2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: ansible-pylibssh not installed, falling back to paramiko
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: To ensure idempotency and correct diff the input configuration lines
should be similar to how they appear if present in the running configuration on
device
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
```

### Remediation attempt 2
`ansible-playbook -i /home/guardian_037/inventory.yaml /home/guardian_037/deploy_golden.yaml --limit S2` (exit 0)

```text
*********************************************************************
S2                         : ok=4    changed=1    unreachable=0    failed=0    skipped=3    rescued=0    ignored=0   


[WARNING]: Collection cisco.ios does not support Ansible version 2.13.13
[WARNING]: Collection ansible.netcommon does not support Ansible version
2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: ansible-pylibssh not installed, falling back to paramiko
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: To ensure idempotency and correct diff the input configuration lines
should be similar to how they appear if present in the running configuration on
device
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
```

### Remediation attempt 3
`ansible-playbook -i /home/guardian_037/inventory.yaml /home/guardian_037/deploy_golden.yaml --limit S5` (exit 0)

```text
*********************************************************************
S5                         : ok=6    changed=1    unreachable=0    failed=0    skipped=1    rescued=0    ignored=0   


[WARNING]: Collection cisco.ios does not support Ansible version 2.13.13
[WARNING]: Collection ansible.netcommon does not support Ansible version
2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: ansible-pylibssh not installed, falling back to paramiko
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: To ensure idempotency and correct diff the input configuration lines
should be similar to how they appear if present in the running configuration on
device
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
[WARNING]: Collection ansible.utils does not support Ansible version 2.13.13
```

### Verified recovered (2026-12-17 07:12:01)
Time to recover: 93 s after 3 attempt(s).

