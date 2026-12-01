from pathlib import Path
from copy import deepcopy
import json, sys
import pytest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from driftguard.engine import scan_resources, apply_safe_remediations, build_report

@pytest.fixture
def snapshot():
    return json.loads((ROOT / 'data/demo_snapshot.json').read_text(encoding='utf-8'))

def test_demo_scans_sixteen_resources_and_finds_eight_drifted_resources(snapshot):
    report = build_report(snapshot)
    assert report['resources_scanned'] == 16
    assert report['drifted_resources'] == 8
    assert report['findings'] == 8

def test_three_low_risk_tag_drifts_are_auto_remediated(snapshot):
    report = build_report(snapshot)
    assert report['safe_remediations_applied_to_demo_snapshot'] == 3
    assert report['remaining_findings_after_safe_remediation'] == 5

def test_five_security_or_operational_findings_require_approval(snapshot):
    report = build_report(snapshot)
    assert report['approval_gated_findings'] == 5
    assert report['critical_findings_auto_remediated'] == 0

def test_public_access_drift_is_never_auto_remediated(snapshot):
    findings = scan_resources(snapshot)
    public = [f for f in findings if f.field in ('public_access', 'public_network_access', 'ingress_cidr')]
    assert public and all(f.action == 'approval_required' and f.severity == 'critical' for f in public)

def test_safe_remediation_does_not_mutate_original_snapshot(snapshot):
    original = deepcopy(snapshot)
    findings = scan_resources(snapshot)
    corrected = apply_safe_remediations(snapshot, findings)
    assert snapshot == original
    assert corrected != snapshot

def test_unknown_drift_defaults_to_manual_review():
    sample = {'resources':[{'resource_id':'x','cloud':'aws','resource_type':'demo','desired':{'unexpected_setting':'secure'},'observed':{'unexpected_setting':'unknown'}}]}
    finding = scan_resources(sample)[0]
    assert finding.action == 'approval_required'
    assert finding.severity == 'medium'

def test_clean_snapshot_has_no_findings():
    sample = {'resources':[{'resource_id':'clean','cloud':'aws','resource_type':'demo','desired':{'tags':{'a':'b'}},'observed':{'tags':{'a':'b'}}}]}
    assert scan_resources(sample) == []

def test_nested_fields_are_compared_as_structured_values(snapshot):
    findings = scan_resources(snapshot)
    tag = next(f for f in findings if f.resource_id == 'aws-s3-audit')
    assert tag.field == 'tags' and tag.desired['Owner'] == 'security'
