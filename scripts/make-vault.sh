#!/usr/bin/env bash
# Create (or re-create) an Ansible Vault file holding a random restic password.
#   scripts/make-vault.sh <vault-file> [vault-password-file]
# If the vault password file does not exist, a random one is generated (mode 600).
# CI uses this to generate a fresh vault password on every run; nothing secret
# is committed - only the encrypted example files.
set -euo pipefail
VAULT_FILE="${1:?usage: $0 <vault-file> [vault-password-file]}"
PASS_FILE="${2:-.vault-pass}"

if [[ ! -s "$PASS_FILE" ]]; then
  umask 077
  openssl rand -base64 32 > "$PASS_FILE"
  echo "generated vault password file $PASS_FILE"
fi

mkdir -p "$(dirname "$VAULT_FILE")"
restic_pw=$(openssl rand -hex 24)
printf -- "---\nvault_backup_restic_password: \"%s\"\n" "$restic_pw" \
  | ansible-vault encrypt --vault-password-file "$PASS_FILE" --output "$VAULT_FILE" -
unset restic_pw
echo "wrote encrypted $VAULT_FILE"
