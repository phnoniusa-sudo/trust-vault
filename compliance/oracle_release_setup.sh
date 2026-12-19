#!/usr/bin/env bash
# Oracle Cloud release database provisioning plan for LastSignal Trust Vault.
# Prepared only. Do not execute this file against any live Oracle Cloud instance
# until the owner gives explicit written approval.
#
# Instance size: not specified by the owner. Leave unset until a size is chosen in writing.
# Database name: not specified by the owner. Leave unset until a name is chosen in writing.
# Database user: not specified by the owner. Leave unset until a user is chosen in writing.
# No password, wallet, or connection string is stored in this file.

set -euo pipefail

echo "Refusing to provision Oracle Cloud. This script is documentation only."
echo "Instance size: unset"
echo "Database name: unset"
echo "Database user: unset"
echo "Alembic migration command, after a release database URL is supplied:"
echo "  alembic -x db_url=<release-database-url> upgrade head"
echo "Current alembic.ini uses sqlalchemy.url = sqlite:///auditchain_local.db."
echo "Point the migration at the release database before running it."
echo "Hash-identical verification command:"
echo "  pytest -q tests/test_prompt43_migrations.py"
exit 1
