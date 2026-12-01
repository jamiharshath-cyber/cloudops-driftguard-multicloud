from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
checks = {
    'AWS S3 public-access block': ('terraform/aws/main.tf', 'aws_s3_bucket_public_access_block'),
    'AWS S3 server-side encryption': ('terraform/aws/main.tf', 'aws_s3_bucket_server_side_encryption_configuration'),
    'AWS admin CIDR is variable-scoped': ('terraform/aws/main.tf', 'cidr_blocks = [var.admin_cidr]'),
    'Azure storage public blob access disabled': ('terraform/azure/main.tf', 'allow_nested_items_to_be_public = false'),
    'Azure storage HTTPS enforced': ('terraform/azure/main.tf', 'https_traffic_only_enabled      = true'),
    'Azure Key Vault purge protection': ('terraform/azure/main.tf', 'purge_protection_enabled      = true'),
    'Azure NSG uses restricted admin CIDR': ('terraform/azure/main.tf', 'source_address_prefix      = var.admin_cidr'),
}
failed = []
for label, (rel, token) in checks.items():
    ok = token in (ROOT / rel).read_text(encoding='utf-8')
    print(f"{'PASS' if ok else 'FAIL'} | {label}")
    if not ok: failed.append(label)
print(f"IaC contract checks: {len(checks)-len(failed)}/{len(checks)} passed")
raise SystemExit(1 if failed else 0)
