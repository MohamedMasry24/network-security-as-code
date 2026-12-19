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

  Edit a config (Git branch)
              |
              v
      Open a pull request
              |
              v
  GitHub Actions runs Batfish tests
              |
       +------+------+
       |             |
     FAIL          PASS
       |             |
       v             v
    Blocked      Merge to main
  (shows rule        |
   and path)         v
              Deploy script
          (backup, push, verify)
                     |
                     v
          core1 / edge1 updated

'''
  Pull live config from devices
              |
              v
     Compare live vs Git
              |
       +------+------+
       |             |
     SAME        DIFFERENT
       |             |
       v             v
   All clear     Alert: device + changed lines
                     |
                     v
          --fix redeploys the Git version 
 '''         

Lab topology: Nimbus Retail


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

<img width="337" height="341" alt="image" src="https://github.com/user-attachments/assets/709937b7-0cb3-45ee-b72f-cdd5a12b1333" />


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


DAY2: 
## Day 2: 16 Dec 2026, moved to the PC, finished Phase 1

### Done
- Studied Linux basics (TryHackMe Linux Fundamentals) before starting
- Moved the lab VM from the laptop to the PC by copying the VM folder
  (12 GB RAM, 4 cores). The laptop's 8 GB was too small for the full lab.
- Installed VS Code on the PC and connected to the VM with Remote SSH
- Deployed the full 8-node lab: all SVIs up, user1 reached web1 across VLANs
- Configured edge1: routed Et1 10.0.0.2/30 to core1, Et2 203.0.113.1/24 to inet1
- Configured OSPF between core1 (1.1.1.1) and edge1 (2.2.2.2),
  with passive interfaces where no routers live
- Saved both router configs into Git (configs/core1.cfg, configs/edge1.cfg)
  and made both routers boot from them
- All Phase 1 tests passed: gateway pings, inter-VLAN routing,
  hosts reach the internet and back, admin1 SSH to both routers,
  destroy and redeploy from Git

### Problems and fixes
- VMware said the VM was "in use": stale .lck lock folders were copied
  with the VM. Closed VMware and deleted the .lck folders.
- VS Code SSH asked for a password for "user": it was using my Windows username.
  Fixed the SSH config with "User mohamed". Learned that "Add New SSH Host"
  and "Connect to Host" are different boxes.
- Git said "not a git repository": I was in my home folder, not the repo.
- Git push rejected: GitHub had a newer commit from the laptop.
  Fixed with git pull (merge), then push.
- Containerlab's runtime folder (lab/clab-nimbus) got committed to Git.
  Removed it from tracking and ignored it with "clab-*/".
- The .gitignore rule did not work: ">>" appended it onto the end of the last
  line, because the file did not end with a new line.
- I edited .state.clab.yaml by mistake: it is Containerlab's own file.
  My topology file is lab/nimbus.clab.yml.
- OSPF did not form: wrong config on edge1, duplicate router ID,
  then docker restart wiped unsaved configs and broke the cables.
  (Full details in the OSPF section.)

### Lessons
- Never use docker restart on lab nodes. Redeploy with Containerlab.
- Save with write memory, then export configs to Git.
- When something fails, check the lower layers first
  (is the link up, do the IPs ping?) before debugging the protocol.
- Always check which folder I am in before running git or editing files.

## OSPF problem: what happened and why

### 1. First OSPF attempt had two config mistakes
- I configured OSPF live on both routers, but I gave edge1 core1's settings
  (network 10.10.0.0/16 and passive Vlan10 to Vlan99). edge1 has no VLANs,
  and it was missing its own network 203.0.113.0/24 and passive Ethernet2.
- I set core1's router ID to 2.2.2.2, the same as edge1.
  Two OSPF routers with the same router ID refuse to become neighbors,
  so no OSPF routes appeared in the routing tables.
- Lesson: each router only advertises its own connected networks.
  The only network both share is the link between them (10.0.0.0/30).

### 2. Running config vs startup config
- Every command I type goes into the running config, which lives in memory.
- "write memory" copies it into the startup config, which survives a reboot.
- core1 had my OSPF changes only in the running config. I never ran write memory.
- edge1 had no startup-config file in the topology, so it had nothing to boot from
  except what was saved on the device itself.

### 3. I restarted the routers with docker restart
- To apply the new router ID, I restarted both containers with "docker restart".
- core1 rebooted and loaded its startup config: the original configs/core1.cfg
  (VLANs, SVIs, Et6), but no OSPF, because OSPF was never saved.
- edge1 came back missing its configuration.

### 4. The restart also broke the virtual cables
- Containerlab creates the cables between devices when it deploys the lab.
- docker restart rebuilds the container but does not reconnect its cables.
- Result: core1 had no Ethernet ports at all. Ethernet6 disappeared,
  every SVI showed "down / lowerlayerdown", and core1 could not ping edge1.
- So even after retyping OSPF, the routers could never become neighbors:
  there was no physical (virtual) link between them.

### 5. The fix
1. Re-entered OSPF on each router with its own settings:
   - core1: router-id 1.1.1.1, networks 10.0.0.0/30 and 10.10.0.0/16,
     passive Vlan10, Vlan20, Vlan30, Vlan99
   - edge1: router-id 2.2.2.2, networks 10.0.0.0/30 and 203.0.113.0/24,
     passive Ethernet2
2. Ran write memory on both routers.
3. Exported both running configs into Git (configs/core1.cfg, configs/edge1.cfg)
   and removed the junk lines at the top of each file.
4. Added "startup-config: ../configs/edge1.cfg" to edge1 in the topology file,
   so edge1 now boots from Git like core1.
5. Redeployed with Containerlab, which recreated the cables.
6. Result: OSPF neighbor FULL, core1 learned 203.0.113.0/24 from OSPF,
   user1 reached inet1, and inet1 reached web1.

### Lessons
- Never use docker restart on lab nodes. Always redeploy with Containerlab,
  which keeps the cables.
- Running config is temporary. Save with write memory, and export to Git.
- Configs that live only on the device can be lost. Configs in Git can always
  be rebuilt. That is the whole point of this project.
- Router IDs must be unique.
- When OSPF does not form, check the basics first: can the two routers
  ping each other on the shared link? If not, it is not an OSPF problem.

### Next
- Evidence screenshots, Phase 1 test table, Why answer, topology diagram
- Phase 2: plant the 6 problems and prove they are real

  <img width="337" height="341" alt="image" src="https://github.com/user-attachments/assets/fd7a47ca-534b-4548-abbc-c643a89d9d5b" />

  now the entire topology is ready for phase 2



  Day 3 :

  I finished Phase 2 :
 In Phase 2 im supposed to Plant the Problems so that later on we see batfish policies in action.

-Guests can reach the Servers VLAN (no filtering between VLANs) . #done on core1

-

-enabled telnet on the core switch using the following commands :     #done on 
#core1(config)#management telnet
#core1(config-mgmt-telnet)#no shutdown
then i used "show mangement telnet" to check if its on.
and here is the confirmation : 

<img width="305" height="83" alt="image" src="https://github.com/user-attachments/assets/5cdeea51-fc3a-452b-8a27-656ca5c99acb" />

-Then i enabled SNMP community public on the switch 
how is it insecure ? 
Ans : because its an old type of SNMP , and the only secure type is SNMPv3

<img width="355" height="214" alt="image" src="https://github.com/user-attachments/assets/b1366c37-a648-4cae-a14b-cbfe2592c4c9" />

-made Edge ACL lets the internet reach db1 on 5432
-A broad permit line placed above a deny line, so the deny can never match (shadowed rule)


<img width="420" height="217" alt="image" src="https://github.com/user-attachments/assets/f8b6e85a-283b-4de4-9990-6e007e9689e8" />


and for the other lines in the ACL , they are lines that must stay allowed like the lines for : 
*Users reach web1 on 443 : Your fixes must not break the business
*Internet reaches web1 on 443 : The public website must stay up
*admin1 SSHs to core1 and edge1 : Admins must keep access


Then we made some tests : 

-From user1: SSH to core1 : Login prompt appears 

<img width="839" height="93" alt="image" src="https://github.com/user-attachments/assets/9246c057-0c3c-4a57-8479-aa436893399b" />

-From guest1: nc -zv to db1 port 5432. The expected result is supposed to be it Connects which is (bad, proves P1)

<img width="976" height="223" alt="image" src="https://github.com/user-attachments/assets/838be0eb-41df-4278-8417-bab912a33c70" />

-From inet1: nc -zv to db1 port 5432 : Connects

<img width="846" height="64" alt="image" src="https://github.com/user-attachments/assets/f7e6562d-f14b-42ef-8c60-1937d1e9ed42" />

-From admin1: telnet core1 . Prompt appears

<img width="880" height="151" alt="image" src="https://github.com/user-attachments/assets/aefa3821-d2f4-4e66-9321-06f4d8a15b95" />

And that was all for Phase 2. 







