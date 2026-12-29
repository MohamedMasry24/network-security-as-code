# Network Security as Code

**Blocks insecure network changes before they reach a device, and catches the ones made by hand.**

![A pull request that opens the firewall is blocked by the policy check](docs/images/blocked-pr.png)

*This pull request added `permit ip any any` to the internet firewall. The check failed, so it can't be merged.*

## The problem

In many networks, engineers change routers and switches by hand. One wrong line can expose a database to the internet, nobody checks it first, and "temporary" changes get forgotten.

This project treats the network like software. Every config lives in Git, every change is tested against security rules, and the devices are compared with Git every 5 minutes.

**Demo video:** coming soon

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

![The drift log shows edge1 no longer matches Git](docs/images/drift-alert.png)

*I opened the firewall directly on the router. The next scheduled check found the exact line, and `drift.py --fix` removed it.*

## What I learned

**All tests passed, but the network was still open.** After fixing the configs, I repeated the attacks on the live lab, and guests still reached the database. Batfish checks what a config *should* do, but the container version of the switch doesn't enforce ACLs on VLAN interfaces. I added the ACL to the physical port and protected SSH on the control plane.

**"Deployed" doesn't mean it worked.** The same limit made the switch refuse two lines during a deploy. The script now compares the device with Git again after every deploy.

## Run it yourself

### The security checks, no lab needed

You only need Docker and Python 3. Batfish reads the config files, so no switch or router is involved.

```bash
git clone https://github.com/MohamedMasry24/network-security-as-code.git
cd network-security-as-code
python3 -m venv venv && source venv/bin/activate
pip install pybatfish pytest pyyaml netmiko
docker run -d --name batfish -p 9996:9996 batfish/allinone
pytest tests/test_policy.py -v
```

You should see 24 passed. Give Batfish a few seconds to start first. To see a failure, add `5 permit ip any any` to the top of `INET-IN` in `configs/edge1.cfg` and run the tests again.

### The full lab

You also need Linux with [Containerlab](https://containerlab.dev), about 12 GB of RAM, and the Arista cEOS image. The image is free with an Arista account, but it can't be shared here. Import it as `ceos:latest`.

```bash
sudo containerlab deploy -t lab/nimbus.clab.yml
export NSAC_USER=admin NSAC_PASSWORD=admin     # the lab defaults
mkdir -p backups
python deploy/deploy.py --dry-run              # show the differences
python deploy/deploy.py                        # change the devices
python deploy/drift.py                         # do they still match Git?
```

Wait a minute or two after the first command, until the devices accept logins.

## Project structure

| Path | What's in it |
|---|---|
| `policy/policies.yaml` | The 12 security rules |
| `configs/` | One config per device, the source of truth |
| `tests/` | Turns each rule into a test |
| `.github/workflows/` | Runs the tests on every pull request |
| `deploy/` | The deploy script and the drift detector |
| `lab/` | The network, as one file |
| `docs/NOTES.md` | Notes and evidence for each phase |

## Limits and next steps

- The tests check security rules, not spelling. Someone still has to read each change.
- cEOS doesn't load ACLs on VLAN interfaces when they're sent as commands, so those two lines are listed as a known difference.
- Editing configs by hand works for 2 devices. For 200, I'd generate them from templates.
- **Next:** send drift alerts and device logs to a SIEM, to see who made a change as well as what changed.
