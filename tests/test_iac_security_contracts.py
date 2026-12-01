from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def test_aws_storage_encryption_and_public_access_block_are_configured():
    source = (ROOT / 'terraform/aws/main.tf').read_text()
    assert 'aws_s3_bucket_server_side_encryption_configuration' in source
    assert 'aws_s3_bucket_public_access_block' in source
    assert 'block_public_acls' in source and 'restrict_public_buckets' in source

def test_aws_security_group_does_not_open_ssh_to_the_internet():
    source = (ROOT / 'terraform/aws/main.tf').read_text()
    assert 'cidr_blocks = [var.admin_cidr]' in source
    ingress = source.split('ingress {', 1)[1].split('}', 1)[0]
    assert '0.0.0.0/0' not in ingress

def test_azure_storage_disables_public_blob_access_and_requires_tls():
    source = (ROOT / 'terraform/azure/main.tf').read_text()
    assert 'allow_nested_items_to_be_public = false' in source
    assert 'min_tls_version                 = "TLS1_2"' in source
    assert 'https_traffic_only_enabled      = true' in source

def test_azure_key_vault_has_purge_protection_and_soft_delete():
    source = (ROOT / 'terraform/azure/main.tf').read_text()
    assert 'purge_protection_enabled      = true' in source
    assert 'soft_delete_retention_days    = 90' in source
