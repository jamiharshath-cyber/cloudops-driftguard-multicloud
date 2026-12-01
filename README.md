# CloudOps DriftGuard — Multi-Cloud IaC, Policy & Recovery

A DevOps portfolio project demonstrating AWS/Azure infrastructure foundations, desired-versus-observed drift detection, approval-gated remediation, Terraform security controls, and Ansible Linux configuration management. The Python engine runs offline against a synthetic snapshot so reviewers can reproduce the results without cloud credentials.

> **Evidence boundary:** the drift report is generated from a synthetic 16-resource fixture. Safe remediations are applied to a copied local JSON snapshot only; no AWS or Azure account is queried or modified. Terraform and Ansible examples require their respective tools and authorized environments.

See [`RESUME_BULLETS.md`](RESUME_BULLETS.md) for two concise, metric-backed project bullets and the evidence boundary.

## Architecture

```mermaid
flowchart TD
  A[Terraform AWS root] --> C[Desired configuration]
  B[Terraform Azure root] --> C
  C --> D[Desired vs observed snapshot]
  D --> E[Python drift policy engine]
  E --> F[Low-risk tag drift: local safe fix]
  E --> G[Security / capacity / backup drift: approval queue]
  H[Ansible Linux baseline] --> I[Approved host configuration]
  J[GitHub Actions] --> K[Unit + IaC contract tests]
  J --> L[Terraform fmt / init / validate]
```

## Measured local results

Run `python scripts/scan_drift.py` to regenerate `reports/drift_report.json`.

| Measurement | Result from included synthetic fixture |
|---|---:|
| Resources scanned | 16 |
| Drifted resources detected | 8 |
| Drift findings | 8 |
| Low-risk tag changes applied to copied demo snapshot | 3 |
| Approval-gated findings | 5 |
| Critical findings auto-remediated | 0 |
| Findings remaining after safe-only remediation | 5 |

The fixture contains eight deliberately injected drift cases. This demonstrates policy behavior; it is not an independently measured cloud-wide detection rate or an actual production remediation result.

## Repository layout

```text
driftguard/                    Drift classification and safe-remediation engine
data/demo_snapshot.json       Synthetic AWS/Azure desired and observed state
scripts/scan_drift.py          Reproducible drift report
scripts/validate_iac_contracts.py  Offline security-contract checks
tests/                         Engine and IaC contract tests
terraform/aws/                 VPC, restricted admin SG, encrypted/private S3
terraform/azure/               Resource group, VNet/NSG, hardened storage, Key Vault
ansible/                       Linux baseline playbook and inventory template
reports/                       Generated scan report
docs/screenshots/              Actual local outputs and architecture
```

## Quick start (Windows Command Prompt)

Install Python 3.10+ and Git. From the extracted project directory:

```bat
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements-dev.txt
py scripts\scan_drift.py
py scripts\validate_iac_contracts.py
py -m pytest
```

Expected scan summary:

```text
Resources scanned: 16
Drifted resources: 8 | Findings: 8
Safe tag remediations applied to demo snapshot: 3
Approval-gated findings: 5
Critical findings auto-remediated: 0
Remaining findings after safe remediation: 5
```

## AWS Terraform (optional)

Prerequisites: Terraform >= 1.6, AWS CLI credentials for a sandbox account, and a reviewed admin CIDR.

```bat
cd terraform\aws
copy terraform.tfvars.example terraform.tfvars
notepad terraform.tfvars
terraform init
terraform fmt -recursive
terraform validate
terraform plan
```

Set `admin_cidr` to a specific trusted `/32` or approved corporate range. Review the plan and costs before applying. The S3 resource enables server-side encryption, versioning and public-access blocks. The demo does not include a state backend; configure an encrypted remote backend with locking before team use.

## Azure Terraform (optional)

Prerequisites: Terraform >= 1.6, Azure CLI login to a sandbox subscription and permission to create the listed resources. Replace `unique_suffix` with a globally unique eight-character lowercase/digit value and set `admin_cidr` to a trusted /32 or corporate CIDR.

```bat
cd ..\azure
copy terraform.tfvars.example terraform.tfvars
notepad terraform.tfvars
terraform init
terraform fmt -recursive
terraform validate
terraform plan
```

The storage account disables public blob access, enforces HTTPS/TLS 1.2 and enables infrastructure encryption. The Key Vault enables purge protection and soft-delete retention. Review subscription policy and region availability before applying.

## Ansible Linux baseline (optional)

Prerequisites: Ansible installed on a control host, SSH connectivity, and a Linux VM you own/administer. Update `ansible/inventory.ini` with the host and connection user. Test with check mode first:

```bat
cd ansible
ansible-inventory --list
ansible-playbook playbooks/linux-baseline.yml --check --diff
```

After reviewing the diff and confirming host compatibility, run without `--check`. The playbook is intentionally limited to installing/enabling Chrony and disabling SSH root login; service names are selected for Debian-family versus other Linux families. Verify host compatibility and access before use.

## Tests and policy behavior

- Drift engine: structured desired/observed comparisons, policy severity classification, copy-on-write safe remediation, unknown drift defaults to manual review.
- IaC contracts: AWS S3 encryption/public-access controls, restricted administrator CIDR, Azure storage TLS/public-access settings and Key Vault deletion protection.
- The 12-test suite never calls cloud APIs or changes infrastructure; a separate script executes seven additional static IaC contract checks.

## Screenshot evidence

![Drift scan results](docs/screenshots/drift-scan-results.png)

![Multi-cloud architecture](docs/screenshots/architecture.png)

## GitHub publishing (Command Prompt)

```bat
gh auth login
cd /d C:\path\to\devops_portfolio\cloudops-driftguard-multicloud
git init
git branch -M main
git add .
git commit -m "Build multi-cloud DriftGuard toolkit"
gh repo create cloudops-driftguard-multicloud --public --source=. --remote=origin --push
```

Choose `--private` to keep the repository private. GitHub Actions runs unit tests, offline IaC security contracts and Terraform formatting/validation; it does not run `terraform apply`.

## Interview talking points

- Explain why not all drift should be auto-remediated and how severity/approval policy avoids unsafe changes.
- Compare desired state, observed state, Terraform plan and configuration-management state.
- Explain S3 public-access blocks, encryption, Azure storage TLS controls and Key Vault purge protection.
- Discuss remote Terraform state, state locking, plan review, identity federation and secret handling as production hardening steps.
