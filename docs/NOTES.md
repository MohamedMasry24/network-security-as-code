Q:Why run Batfish against a model instead of testing on the real devices? 

# Network Security as Code: Project 

Problem statement : 

In many companies,Engineers change the routers and switches by hand.
That causes some security concerns : 
1. Mistakes slip through (one wrong ACL line can expose servers).
2. Nobody reviews or tests changes before they go live.
3. Drift: devices slowly stop matching the security policy.

Solution : 
How about we treat the network as a software:
-We use Git as the source of truth(the heart) for every device configuration.
-we write security rules as code (policies.YAML)
-Every change is tested automatically with Batfish before it goes live
-Approved changes are deployed automatically. Nobody types into routers.
- A drift detector catches anyone who changes a device by hand.

and here  is a visual in order to make things clear :

## How a change flows
```
  You edit a config (Git branch)
              |
              v
      Open a pull request
```

## Drift detection (runs every 5 min)
```
  Pull live config from devices
              |
              v
     Compare live vs Git
```

## The tools
- Containerlab + Docker: build the virtual network from a YAML file
- Arista cEOS: the routers/switches (commands close to Cisco IOS)
- Batfish: models the network from configs, checks security rules
- Python (pytest, Netmiko): tests, deployment, drift detection
- GitHub Actions: runs the checks on every pull request



Ans:
1. Safety: you test a change before it touches any device, so a bad change can't cause an outage or open a hole while you're testing it.
2. Coverage: a ping tests one path at a time. Batfish checks every possible packet through the whole network at once.
3. Speed and automation: it only needs the config files, so it can run in a pipeline on every pull request, without a live network.


## 14 Dec 2026: Phase 0 finished, Phase 1 started

### Done
- Finished Phase 0 setup on the laptop VM (Ubuntu Server, 4 GB RAM)
- Installed Docker, Containerlab, Python venv (pybatfish, netmiko, pytest, pyyaml) and Batfish
- Connected VS Code to the VM with Remote SSH, so I work from VS Code instead of the VMware console
- Created an Arista account and imported the cEOS image (ceos:latest, 874 MB)
- Created the private GitHub repo, set up an SSH key for the VM, cloned it
- Created the folder structure (lab, configs, policy, tests, deploy, .github/workflows, docs) and .gitignore
- Phase 1 warm-up: deployed core1 + user1, configured VLAN 10 and SVI 10.10.10.1/24, user1 pinged its gateway
- Configured core1: VLANs 10, 20, 30, 99 (named), SVIs for each, access ports Et1 to Et5, routed port Et6 (10.0.0.1/30)
- Saved core1's config into configs/core1.cfg and made it the startup config
- Wrote the full 8-node topology (core1, edge1, 6 hosts) with host IPs and routes set on boot

### Problems and fixes
- Batfish container clashed with an existing name: the second run had already worked, Ctrl+Z only pauses jobs (use Ctrl+C to cancel)
- python not found: the venv was not active, added activation to ~/.bashrc
- Arista blocks Hotmail and Gmail registration: used my university email
- cEOS upload over VS Code dropped during reconnects: verified the image with docker images
- Put IP addresses on access ports by mistake: access ports are Layer 2, the IP goes on the SVI (interface VlanX)
- YAML errors: indentation is part of the structure, spaces only, space after ":" and after "-"
- Containerlab said "repository not found": it could not find my file and treated the path as a GitHub repo
- Edited a second copy of the topology in deploy/ by mistake: Containerlab only reads lab/nimbus.clab.yml
- SSH dropped: laptop on battery throttles the VM, keep the charger plugged in while the lab runs

### Next
- Redeploy and verify all 8 nodes are running
- Test that every host pings its gateway, and inter-VLAN routing (user1 to web1)
- Configure edge1 (Et1 10.0.0.2/30, Et2 203.0.113.1/24) and routing between core1 and edge1
