from pathlib import Path
import argparse, json, sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from driftguard.engine import build_report

def main():
    parser = argparse.ArgumentParser(description='Scan synthetic desired/observed AWS and Azure resource state')
    parser.add_argument('--snapshot', default='data/demo_snapshot.json')
    parser.add_argument('--output', default='reports/drift_report.json')
    args = parser.parse_args()
    snapshot = json.loads((ROOT / args.snapshot).read_text(encoding='utf-8'))
    report = build_report(snapshot)
    target = ROOT / args.output
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(f"Resources scanned: {report['resources_scanned']}")
    print(f"Drifted resources: {report['drifted_resources']} | Findings: {report['findings']}")
    print(f"Safe tag remediations applied to demo snapshot: {report['safe_remediations_applied_to_demo_snapshot']}")
    print(f"Approval-gated findings: {report['approval_gated_findings']}")
    print(f"Critical findings auto-remediated: {report['critical_findings_auto_remediated']}")
    print(f"Remaining findings after safe remediation: {report['remaining_findings_after_safe_remediation']}")
    print(f"Report: {target.relative_to(ROOT)}")
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
