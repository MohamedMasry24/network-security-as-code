from pathlib import Path
import pytest
import yaml
from pybatfish.datamodel.flow import HeaderConstraints, PathConstraints

RULES = yaml.safe_load(open("policy/policies.yaml"))


rule_names = []
for r in RULES:
    rule_names.append(r["id"])


@pytest.mark.parametrize("rule", RULES, ids=rule_names)
def test_rule_has_fields(rule):
    assert "id" in rule
    assert "type" in rule
    

DENY_RULES = []
for r in RULES: 
    if r["type"] == "deny_flow":
     DENY_RULES.append(r)


@pytest.mark.parametrize("rule", DENY_RULES)
def test_deny_flow(bf, rule):
    headers = HeaderConstraints(
        srcIps=rule["src"],
        dstIps=rule["dst"],
        ipProtocols=["tcp"],
        dstPorts=str(rule["port"]) if "port" in rule else None,
    )
    path = PathConstraints(startLocation=rule["start"])


    result = bf.q.reachability(pathConstraints=path, headers=headers).answer().frame()
    assert len(result) == 0, f"{rule['id']} is violated:\n{result.to_string()}"


ALLOW_RULES = []
for r in RULES:
    if r["type"] == "allow_flow":
        ALLOW_RULES.append(r)


@pytest.mark.parametrize("rule", ALLOW_RULES)
def test_allow_flow(bf, rule):
    headers = HeaderConstraints(
        srcIps=rule["src"],
        dstIps=rule["dst"],
        ipProtocols=["tcp"],
        dstPorts=str(rule["port"]) if "port" in rule else None,
    )
    path = PathConstraints(startLocation=rule["start"])

    result = bf.q.reachability(pathConstraints=path, headers=headers).answer().frame()
    assert len(result) > 0, f"{rule['id']} is broken: no path found"    


CONFIG_RULES = []
for r in RULES:
    if r["type"] == "config_absent" and "pattern" not in r:
        CONFIG_RULES.append(r)


@pytest.mark.parametrize("rule", CONFIG_RULES)
def test_config_absent(rule):
    for device in rule["devices"]:
        text = Path(f"configs/{device}.cfg").read_text()
        assert rule["bad_line"] not in text, f"{rule['id']}: {device} has the bad setting"    



SECTION_RULES = []
for r in RULES:
    if r["type"] == "config_absent" and "pattern" in r:
        SECTION_RULES.append(r)


@pytest.mark.parametrize("rule", SECTION_RULES)
def test_section_setting_absent(rule):
    for device in rule["devices"]:
        inside = False
        for line in Path(f"configs/{device}.cfg").read_text().splitlines():
            if line.strip() == rule["pattern"]:
                inside = True
            elif not line.startswith(" "):
                inside = False
            elif inside:
                assert line.strip() != rule["bad_line"], f"{rule['id']}: {device} has it enabled"        


ACL_RULES = []
for r in RULES:
    if r["type"] == "acl_hygiene":
        ACL_RULES.append(r)


@pytest.mark.parametrize("rule", ACL_RULES)
def test_acl_hygiene(bf, rule):
    result = bf.q.filterLineReachability().answer().frame()
    assert len(result) == 0, f"{rule['id']}: dead ACL lines found:\n{result}"