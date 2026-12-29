# Network Security as Code

**Blocks insecure network changes before they reach a device, and catches the ones made by hand.**

<img width="654" height="217" alt="blocked-pr" src="https://github.com/user-attachments/assets/d9a7ce4d-0d6b-4a2e-8e31-d7dccf3877c1" />


*This pull request added `permit ip any any` to the internet firewall. The check failed, so it can't be merged.*

## The problem

In many networks, engineers change routers and switches by hand. One wrong line can expose a database to the internet, nobody checks it first, and "temporary" changes get forgotten.

This project treats the network like software. Every config lives in Git, every change is tested against security rules, and the devices are compared with Git every 5 minutes.



## How it works

```mermaid
flowchart TD
    A[Edit a config] --> B[Pull request]
    B --> C{Batfish checks<br/>12 security rules}
    C -- unsafe --> D[Merge blocked]
    C -- safe --> E[Merge to main]
    E --> F[deploy.py<br/>backup, diff, deploy]
    F --> G[Live devices]
    G -- every 5 minutes --> H[drift.py<br/>compares with Git]
    H -- changed by hand --> I["Alert, or --fix"]
```

| Step | Tool | What it does |
|---|---|---|
| Check | Batfish, pytest, GitHub Actions | Tests every pull request and blocks the merge if a rule is broken |
| Deploy | Python, Netmiko | Backs up the device, shows the difference, then replaces the whole config |
| Watch | Python, cron | Finds changes that were made directly on a device |

## The network

A small company, built with Arista cEOS and Containerlab.

```mermaid
flowchart TB
    inet1[inet1<br/>the internet] --- edge1[edge1<br/>internet router]
    edge1 -- OSPF --- core1[core1<br/>L3 switch]
    core1 --- v10[VLAN 10 Users<br/>user1]
    core1 --- v20[VLAN 20 Guests<br/>guest1]
    core1 --- v30[VLAN 30 Servers<br/>web1, db1]
    core1 --- v99[VLAN 99 Management<br/>admin1]
```

## Results

I planted six real security mistakes, proved that each one worked, and then let the pipeline find them.

| Problem | Before | After |
|---|---|---|
| Guests can reach the servers | Open | Blocked |
| SSH to the devices from every subnet | Open | Management only |
| Telnet enabled | On | Off |
| Default SNMP community `public` | Present | Removed |
| The internet can reach the database | Open | Blocked |
| Firewall line that never matches | Present | Removed |
| **Policy tests** | **8 of 24 failed** | **24 of 24 passed** |

Four of the rules check that good traffic **still works**, like customers reaching the website. Without them, blocking everything would pass every test.

### Catching a change made by hand

<img width="720" height="148" alt="drift-alert" src="https://github.com/user-attachments/assets/86c105d5-6214-4009-b922-95dc56da5bbe" />


*I opened the firewall directly on the router. The next scheduled check found the exact line, and `drift.py --fix` removed it.*






