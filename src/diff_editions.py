import json

with open("results/frontier-nov17.json", encoding="utf-8") as f:
    old_data = {r["service"]: r["extraction"] for r in json.load(f)}
with open("results/frontier.json", encoding="utf-8") as f:
    new_data = {r["service"]: r["extraction"] for r in json.load(f)}

lines = ["# SLA Edition Diff: Nov 17, 2026 vs. Dec 1, 2026\n"]
changes_found = 0

for svc, new_ext in new_data.items():
    old_ext = old_data.get(svc)
    if not old_ext:
        lines.append(f"## {svc}\n- **NEW SERVICE** added in Dec 1, 2026 edition (uptime: `{new_ext.get('uptime_commitment_percent')}%`)\n")
        changes_found += 1
        continue

    diffs = []
    for field in ["uptime_commitment_percent", "credit_tiers", "exclusions"]:
        if old_ext.get(field) != new_ext.get(field):
            diffs.append(f"- **{field}**:\n  - Nov 17: `{old_ext.get(field)}`\n  - Dec 1: `{new_ext.get(field)}`")

    if diffs:
        changes_found += 1
        lines.append(f"## {svc}\n" + "\n".join(diffs) + "\n")

if changes_found == 0:
    lines.append("No numeric SLA commitment or credit tier changes detected across the 25 monitored services between Nov 17 and Dec 1, 2026.\n")
else:
    lines.insert(1, f"Detected **{changes_found}** service(s) with SLA updates across 25 monitored services:\n")

report = "\n".join(lines)
with open("results/changes.md", "w", encoding="utf-8") as f:
    f.write(report)
print(report)
