"""Read `ansible-inventory --list` JSON on stdin; assert the vaulted restic password decrypted."""

import json
import sys

hostvars = json.load(sys.stdin)["_meta"]["hostvars"]
assert hostvars, "inventory has no hosts"
for host, hv in hostvars.items():
    pw = hv.get("vault_backup_restic_password", "")
    assert len(pw) >= 16, f"{host}: vault_backup_restic_password missing or too short"
print(f"vault decrypted for {len(hostvars)} hosts")
