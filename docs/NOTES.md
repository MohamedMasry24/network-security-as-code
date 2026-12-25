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


##PHASE 3 : Planting Security Checks with Batfish

we will be designing the policies and connect everything with batfish to make everything works.

How does batfish operates:
How it works, in 4 steps:

Read. Your test uploads the configs/ folder (core1.cfg, edge1.cfg). This is called a snapshot.

Parse and model. Batfish understands Arista syntax. It figures out the interfaces, VLANs, IPs, OSPF routes, and ACLs, then builds the routing tables the devices would have.

Ask a question. Your test sends one, like reachability: "starting at core1[Vlan20], can a TCP packet from 10.10.20.0/24 reach 10.10.30.0/24?" The start location matters because Batfish needs to know where the packet enters the network.

Get an answer. Batfish follows the packet hop by hop through routes, VLANs, and ACLs. It returns a table of every flow that makes it through. An empty table means nothing gets through.

think of it as if it's like a map app that knows every road and every locked gate. You ask "can a car get from here to there?" and it tells you, without driving anywhere.

# first: policies.YAML

- first of all we designed the policies file which was made in YAML.
* we designed it based on the flaws we had in the 2nd phase.
* we made rules for authorized and non authorized packets, which with the use of batfish it will check the rules.
* for shadowed ACLs we ask Batfish which ACL lines can never match, and the test fails if any exist.
* and for configurations that are not allowed to be configured like for example telnet / SNMP community , we made a pattern that python scan for.
(batfish isn't used here).
*lastly we mapped all the srcs to their specific SVIs or devices.
I won't explain it much since the code since the language itself almost plain english.


# secondly conftest.py

Before any test runs, copy my configs, connect to Batfish, upload them, and hand the ready connection to every test.

here we made functions for every type of config.

**REPO_ROOT = Path(__file__).resolve().parent.parent**

this finds the project folder , so the code works from ny directory.

**@pytest.fixture(scope="session")
def bf(tmp_path_factory)**:

every tests will need a ready batfish connection. and without that , we would be copying the same setup code into all 24 tests.

so to solve this : bf gets Batfish ready with my configs once per test run, and every test reuses it

**@pytest.fixture** says: "this function prepares something tests need." The function is named bf, so any test with an argument called bf automatically receives what this function returns. scope="session" means it runs once for the whole test run, then every test reuses it.


**snapshot_dir = tmp_path_factory.mktemp("snapshot")
    shutil.copytree(REPO_ROOT / "configs", snapshot_dir / "configs")**

this makes a temp folder and copies configs/ into it. Batfish wants a folder with a configs subfolder , and copying it never touches the real files.


**session = Session(host="localhost")
    session.set_network("nimbus")
    session.init_snapshot(str(snapshot_dir), name="baseline", overwrite=True)
    return session**

**session = Session(host="localhost")** : we connect to the Batfish container on port 9996
**set_network("nimbus")** picks a project name inside Batfish.

**init_snapshot(...)** uploads the configs, and Batfish parses them. The parse warnings come from here.

**return session** hands the connection to the tests. That session is what your tests call bf.


# Thirdly test_policy.py

basically this file reads each rule from the YAML, checks the network against it, and reports pass or fail.
this file acts as the final judge. it turns every rule in policies.yaml into a pass or fail result.
We input the rules plus the network model (bf from conftest.py) and the config files.
it classifies the rules for every line , ex:(Batfish for traffic and ACLs, plain text reading for Telnet and SNMP).
and at the end it gives the output of PASS if the network follows the rule, FAIL with a message if it doesn't.



first we loaded the rules :

**from pathlib import Path # read the files
import pytest  
import yaml    # so we can read policies.yaml
from pybatfish.datamodel.flow import HeaderConstraints, PathConstraints
#batfish's way tp describe a packet and where it starts.**


**RULES = yaml.safe_load(open("policy/policies.yaml")) # used for loading the rules from policies.yaml.**

basicallty it opens the YAML file and turns every rule into a dictionary,and rule["id"] gives that rule's id. This is the link between the YAML and the code.


**rule_names = []
for r in RULES:
    rule_names.append(r["id"])  
 #used for collecting names.**

it starts with an empty list, goes through each rule, and adds its id.The result is a list like ["NO-GUEST-TO-SERVERS", "NO-USERS-SSH-TO-ROUTERS", ...]. These are only labels, so the test output shows readable names instead of rule0, rule1.


**@pytest.mark.parametrize("rule", RULES, ids=rule_names)
def test_rule_has_fields(rule):
    assert "id" in rule
    assert "type" in rule**
#acts as the first test

**parametrize** means "run this test once for every item in RULES", and each time the argument rule is the next rule. That makes 12 runs from one function.
**ids=rule_names** gives each run its readable label.
**The two assert lines** check that every rule has an id and a type. If you forget one when writing a new rule, the test fails and tells you which rule is broken.

There is also other tests that were in the file for every type,they follow the same structure as the first rule but its kind of more specifc.

- test_deny_flow: asks Batfish if blocked traffic can get through. Passes when nothing does.
- test_allow_flow: same question for traffic that must work. Passes when something gets through.
- test_config_absent: reads the config text and fails if the bad line is there (SNMP).
- test_section_setting_absent: same, but only inside one section (Telnet).
- test_acl_hygiene: asks Batfish for ACL lines that can never match.

<img width="2720" height="2080" alt="nsac_phase3_file_connections" src="https://github.com/user-attachments/assets/2050a49b-0149-413c-836e-e4ae2ab14ba2" />

This visual connects the dots and shows how everything is connected.

### Results
```
|          Test                   | Result                         |
|---------------------------------|--------------------------------|
| 3.0 Batfish connects            | Passed                         |
| 3.1 Insecure baseline is caught | 8 failed, 16 passed (expected) |
| 3.2 Allowed traffic still works | 4 passed                       |
| 3.3 Failure shows the full path | Passed                         |
| 3.4 A new bad line is caught    | Done at the end of Phase 4     |
```

<img width="958" height="459" alt="image" src="https://github.com/user-attachments/assets/7b779bb6-fdd9-4f31-abd5-98149a09ba55" />

<img width="1045" height="241" alt="image" src="https://github.com/user-attachments/assets/f1fdd505-4400-40b3-8046-07b83bb7ed26" />

## Phase 4 : Fix the Network Through Git

first of all we created a new branch called fix/segmentation

Every fix was an edit to `configs/`, tested with pytest and committed on `fix/segmentation`. No commands were typed on the routers.

```
|         Problem                 |                     Fix                          |
|---------------------------------|--------------------------------------------------|
| P1 Guests reach servers on 5432 | ACL on Vlan20 denies guests to the server subnet |
| P2 SSH from every subnet        | SSH denied inbound on Vlan10 and Vlan20          |
| P3 Telnet enabled               | Telnet shut down on core1                        |
| P4 Default SNMP community       | Removed, SNMP isn't needed                       |
| P5 Internet reaches db1         | Removed the broad permit to the server subnet    |
| P6 Shadowed ACL line            | Same fix as P5                                   |
```

**Problem 1: Guests reach the servers**

Nothing was filtering traffic between the guests and the servers. I created an ACL that denies it and applied it on the guest VLAN.

<img width="335" height="88" alt="P1_a_guest_acl" src="https://github.com/user-attachments/assets/1c973ee6-6d74-453f-9ed9-e332b8dd59ce" />

<img width="364" height="100" alt="P1_b_applied_on_vlan20" src="https://github.com/user-attachments/assets/386b8b53-8f16-440c-907b-626092b08b8f" />



**Problem 2 : SSH from every subnet**

<img width="725" height="529" alt="image" src="https://github.com/user-attachments/assets/cbbca116-14a2-477e-9d29-9fb4864b807b" />

we created an ACL so that guests and users dont connect. 
The live lab ignored this ACL for SSH, so I also protected the control plane on both routers.

**Problem 3 : Telnet enabled**

<img width="506" height="147" alt="image" src="https://github.com/user-attachments/assets/f956c278-7644-4c80-aeee-1e4f653b7e0b" />

the highlighted message shows that the telnet is up. A solution to it is to simply shut it down.

<img width="407" height="180" alt="image" src="https://github.com/user-attachments/assets/ad49ff92-e972-4371-93cf-ff8c1a580e70" />

**Problem 4 : Default SNMP community.**

<img width="576" height="226" alt="image" src="https://github.com/user-attachments/assets/d1019b74-0b57-44d1-9ab1-d892536bc0d3" />

fix: simply shutting it down 

<img width="627" height="210" alt="image" src="https://github.com/user-attachments/assets/1412ddd6-9dd6-4ec2-8006-bab2a574070c" />

**Problems 5 and 6: Internet reaches db1, and a shadowed ACL line**

Line 20 let the internet reach every server. Line 30 was meant to protect db1, but line 20 matched first, so it never ran.

<img width="463" height="228" alt="P5_P6_a_before" src="https://github.com/user-attachments/assets/d3b3319e-9b33-4b5d-a890-6279abb61ce6" />

Deleting line 20 fixed both. The website still works, because line 10 allows it.

<img width="463" height="113" alt="P5_P6_b_after" src="https://github.com/user-attachments/assets/9c3f4924-1f6f-472a-a7b5-55c1b4ec21c9" />


After all the problems got patched , we ended up with a test that has 0 problems. 
----------------------------------------------------------------------------------------
<img width="1030" height="446" alt="Result_24_passed" src="https://github.com/user-attachments/assets/fd3c9f01-837d-48a7-9b54-2b4538b56397" />

**Why 24 tests for 12 rules?** Each rule is checked twice:

1. **Is the rule written correctly?** It must have an `id` and a `type`. (12 tests)
2. **Does the network follow it?** (12 tests)

And that was about it for phase 4.


## PHASE 5 : Creating a CI gate 

Every pull request into `main` is now tested by GitHub. It starts Batfish on a fresh machine, runs the 24 tests on the configs, and blocks the merge if one fails.

- **Workflow** (`policy-check.yml`): runs the tests and says pass or fail.
- **Ruleset on `main`**: refuses the merge unless the tests pass. No exceptions.

<img width="826" height="910" alt="6_phase5_actions_24_passed" src="https://github.com/user-attachments/assets/d930b5e3-4055-4a62-b562-28d5c22355da" />


| Test | Result |
|---|---|
| 5.1 Pull request adding `permit ip any any` | Check failed, merge blocked |
| 5.2 Failure log | Names both broken rules and shows the path to the database |
| 5.3 Pull request with a harmless description | Check passed, merge allowed |
| 5.4 Direct push to `main` | Rejected |


**5.1: the insecure change is blocked**

<img width="782" height="639" alt="7_phase5_bad_pr_blocked" src="https://github.com/user-attachments/assets/9883f5b3-4c2f-45fe-809f-f50e59f218ff" />


**5.2: the log shows what broke**

<img width="1557" height="823" alt="8_phase5_failure_log" src="https://github.com/user-attachments/assets/42c7f86f-7f37-41aa-b9ab-860e255bf00d" />

**5.3: a safe change goes through**

<img width="1112" height="655" alt="9_phase5_good_pr_passes" src="https://github.com/user-attachments/assets/2fef3804-af57-492b-a534-46985001f563" />

**5.4: nobody can skip the check**

<img width="924" height="325" alt="10_phase5_direct_push_rejected" src="https://github.com/user-attachments/assets/fb64d3d3-c46e-41bc-9d2f-db51d3fbcef0" />


**Limit:** the tests check security rules, not spelling, so someone still has to read each change.

**Why: what real outage or breach would this have stopped?**

Ans :
**Outage:** an ACL that's too strict cuts customers off from the website.
**Exposed database:** a "temporary" firewall rule opens it to the internet and gets forgotten.






