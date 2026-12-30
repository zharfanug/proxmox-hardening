# Report: one line per item of the tasks tagged ph_item that is not ok,
# and a summary per host at the end.
#   ok | differs | missing | off | failed
# An item is "missing" when it is a dict with ph_exists: false; "off" with
# ph_optional: true (reported only, not a fault).
# Changes made by the hardening playbooks are listed before the report.
# PH_REPORT_JSON=<file>: also write the report there (host -> items).
from __future__ import annotations

import json
import os

from ansible.plugins.callback import CallbackBase

DOCUMENTATION = """
name: ph_report
type: aggregate
short_description: per-item report of the hardening check
description: Lists every item of the tasks tagged ph_item that is not ok, with a summary per host.
requirements: [enable in ansible.cfg (callbacks_enabled)]
"""


class CallbackModule(CallbackBase):
    CALLBACK_VERSION = 2.0
    CALLBACK_TYPE = "aggregate"
    CALLBACK_NAME = "ph_report"
    CALLBACK_NEEDS_ENABLED = True

    def __init__(self):
        super().__init__()
        self.rows = {}      # host -> list of (status, task, label), check
        self.applied = {}   # the same for plays that change the host
        self.check = False

    def v2_playbook_on_play_start(self, play):
        self.check = bool(play.check_mode)

    def _add(self, result, status):
        task = result._task
        if "ph_item" not in (task.tags or []):
            return
        r = result._result
        item = r.get("item")
        label = r.get("_ansible_item_label", item)
        if isinstance(label, dict):
            label = label.get("path") or label.get("name") or str(label)
        if status == "changed" and self.check and isinstance(item, dict):
            if item.get("ph_optional"):
                status = "off"
            elif item.get("ph_exists") is False:
                status = "missing"
        if status == "changed" and self.check:
            status = "differs"
        name = task.get_name().split(" : ")[-1]
        rows = self.rows if self.check else self.applied
        rows.setdefault(result._host.get_name(), []).append((status, name, str(label if label is not None else "")))

    def _status(self, result):
        return "changed" if result._result.get("changed") else "ok"

    def v2_runner_item_on_ok(self, result):
        self._add(result, self._status(result))

    def v2_runner_item_on_failed(self, result):
        self._add(result, "failed")

    def v2_runner_on_ok(self, result):
        if "results" not in result._result:
            self._add(result, self._status(result))

    def v2_runner_on_failed(self, result, ignore_errors=False):
        if "results" not in result._result:
            self._add(result, "failed")

    def v2_playbook_on_stats(self, stats):
        for host in sorted(self.applied):
            rows = [r for r in self.applied[host] if r[0] != "ok"]
            self._display.banner(f"CHANGES {host}: {len(rows) or 'none'}")
            for status, name, label in rows:
                self._display.display(f"  {status:<14} {name:<20} {label}")
        if self.rows:
            self._display.banner("HARDENING REPORT")
        for host in sorted(self.rows):
            rows = self.rows[host]
            counts = {}
            for status, _, _ in rows:
                counts[status] = counts.get(status, 0) + 1
            summary = ", ".join(f"{n} {status}" for status, n in sorted(counts.items()))
            self._display.display(f"{host}: {len(rows)} items: {summary}")
            for status, name, label in rows:
                if status != "ok":
                    self._display.display(f"  {status:<14} {name:<20} {label}")
        path = os.environ.get("PH_REPORT_JSON")
        if path:
            def as_dicts(hosts):
                return {h: [{"status": s, "task": n, "item": i} for s, n, i in r] for h, r in hosts.items()}
            with open(path, "w") as f:
                json.dump({"hosts": as_dicts(self.rows), "changes": as_dicts(self.applied)}, f, indent=1)
