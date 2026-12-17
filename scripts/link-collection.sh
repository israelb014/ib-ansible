#!/usr/bin/env bash
# Expose this checkout as the israelb014.baseline collection under ./collections
# so playbooks can use the FQCN without building/installing a tarball first.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$root/collections/ansible_collections/israelb014"
ln -sfn "$root" "$root/collections/ansible_collections/israelb014/baseline"
echo "linked $root as israelb014.baseline"
