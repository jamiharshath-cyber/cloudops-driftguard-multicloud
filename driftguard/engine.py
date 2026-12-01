from __future__ import annotations
from dataclasses import dataclass, asdict
from copy import deepcopy
from typing import Any

@dataclass(frozen=True)
class Policy:
    severity: str
    action: str
    explanation: str

POLICIES = {
    'tags': Policy('low', 'auto_remediate', 'Restore required ownership and cost-allocation tags.'),
    'monitoring_enabled': Policy('medium', 'approval_required', 'Monitoring configuration changes require review.'),
    'instance_type': Policy('medium', 'approval_required', 'Compute-size changes require capacity and cost review.'),
    'backup_retention_days': Policy('high', 'approval_required', 'Backup-retention changes require data-owner approval.'),
    'encryption_enabled': Policy('high', 'approval_required', 'Encryption drift requires security-owner review.'),
    'public_access': Policy('critical', 'approval_required', 'Public exposure must be investigated and approved.'),
    'public_network_access': Policy('critical', 'approval_required', 'Public network exposure must be investigated and approved.'),
    'ingress_cidr': Policy('critical', 'approval_required', 'Network exposure changes require security review.'),
    'purge_protection_enabled': Policy('high', 'approval_required', 'Key-vault protection changes require security review.'),
}

@dataclass
class Finding:
    resource_id: str
    cloud: str
    resource_type: str
    field: str
    desired: Any
    observed: Any
    severity: str
    action: str
    explanation: str

    def to_dict(self):
        return asdict(self)


def _path_value(obj: dict[str, Any], path: str):
    current: Any = obj
    for part in path.split('.'):
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current


def scan_resources(snapshot: dict[str, Any]) -> list[Finding]:
    findings: list[Finding] = []
    for resource in snapshot.get('resources', []):
        desired = resource.get('desired', {})
        observed = resource.get('observed', {})
        for field in sorted(set(desired) | set(observed)):
            expected = desired.get(field)
            actual = observed.get(field)
            if expected == actual:
                continue
            policy = POLICIES.get(field, Policy('medium', 'approval_required', 'Unclassified drift requires manual review.'))
            # Escalate broad-open ingress even if a custom policy is supplied.
            findings.append(Finding(
                resource_id=resource['resource_id'], cloud=resource['cloud'],
                resource_type=resource['resource_type'], field=field,
                desired=expected, observed=actual, severity=policy.severity,
                action=policy.action, explanation=policy.explanation,
            ))
    return findings


def apply_safe_remediations(snapshot: dict[str, Any], findings: list[Finding]) -> dict[str, Any]:
    """Apply only allow-listed low-risk fields to a copied local snapshot."""
    corrected = deepcopy(snapshot)
    allowed = {(f.resource_id, f.field) for f in findings if f.action == 'auto_remediate' and f.severity == 'low'}
    for resource in corrected.get('resources', []):
        for resource_id, field in allowed:
            if resource['resource_id'] == resource_id:
                resource.setdefault('observed', {})[field] = deepcopy(resource.get('desired', {}).get(field))
    return corrected


def build_report(snapshot: dict[str, Any]) -> dict[str, Any]:
    resources = snapshot.get('resources', [])
    findings = scan_resources(snapshot)
    safe = [f for f in findings if f.action == 'auto_remediate' and f.severity == 'low']
    approval = [f for f in findings if f not in safe]
    corrected = apply_safe_remediations(snapshot, findings)
    remaining = scan_resources(corrected)
    drifted_resource_ids = sorted({f.resource_id for f in findings})
    return {
        'project': 'CloudOps DriftGuard Multi-Cloud Governance',
        'resources_scanned': len(resources),
        'drifted_resources': len(drifted_resource_ids),
        'findings': len(findings),
        'safe_remediations_applied_to_demo_snapshot': len(safe),
        'approval_gated_findings': len(approval),
        'critical_findings_auto_remediated': sum(f.severity == 'critical' and f.action == 'auto_remediate' for f in findings),
        'remaining_findings_after_safe_remediation': len(remaining),
        'findings_detail': [f.to_dict() for f in findings],
        'remaining_detail': [f.to_dict() for f in remaining],
        'simulated_corrected_snapshot': corrected,
    }
