from pathlib import Path
import pytest
import yaml


RULES = yaml.safe_load(open("policy/policies.yaml"))


rule_names = []
for r in RULES:
    rule_names.append(r["id"])


@pytest.mark.parametrize("rule", RULES, ids=rule_names)
def test_rule_has_fields(rule):
    assert "id" in rule
    assert "type" in rule

    