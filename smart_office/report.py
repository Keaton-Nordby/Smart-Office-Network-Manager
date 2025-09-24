from __future__ import annotations

from pathlib import Path
from datetime import datetime
from jinja2 import Environment, BaseLoader

from . import db


REPORTS_DIR = Path("reports")
REPORTS_DIR.mkdir(exist_ok=True)


TPL = """
<!doctype html>
<html>
<head>
  <meta charset=\"utf-8\" />
  <title>Smart Office Report</title>
  <style>
    body { font-family: system-ui, Arial, sans-serif; margin: 20px; }
    table { border-collapse: collapse; width: 100%; margin-bottom: 24px; }
    th, td { border: 1px solid #ddd; padding: 6px; font-size: 13px; }
    th { background: #f5f5f5; text-align: left; }
  </style>
  </head>
<body>
  <h1>Smart Office Snapshot</h1>
  <p>Generated: {{ now }}</p>
  <h2>Devices</h2>
  <table>
    <tr><th>ID</th><th>Hostname</th><th>Type</th><th>IP</th><th>VLAN</th><th>Status</th><th>Usage</th></tr>
    {% for d in devices %}
      <tr>
        <td>{{ d['id'] }}</td>
        <td>{{ d['hostname'] }}</td>
        <td>{{ d['device_type'] }}</td>
        <td>{{ d['ip_address'] or '-' }}</td>
        <td>{{ d['vlan_number'] or '-' }}</td>
        <td>{{ d['status'] }}</td>
        <td>{{ '%.1f'|format(d['usage_mbps']) }}</td>
      </tr>
    {% endfor %}
  </table>
  <h2>Recent Events</h2>
  <table>
    <tr><th>ID</th><th>Type</th><th>Severity</th><th>Message</th><th>Device</th><th>When</th></tr>
    {% for e in events %}
      <tr>
        <td>{{ e['id'] }}</td>
        <td>{{ e['event_type'] }}</td>
        <td>{{ e['severity'] }}</td>
        <td>{{ e['message'] }}</td>
        <td>{{ e['device_id'] or '-' }}</td>
        <td>{{ e['created_at'] }}</td>
      </tr>
    {% endfor %}
  </table>
</body>
</html>
"""


def generate_report() -> Path:
    env = Environment(loader=BaseLoader())
    template = env.from_string(TPL)
    html = template.render(
        now=datetime.utcnow().isoformat(timespec="seconds") + "Z",
        devices=db.list_devices(),
        events=db.list_events(100),
    )
    out = REPORTS_DIR / "smart_office_report.html"
    out.write_text(html, encoding="utf-8")
    return out


if __name__ == "__main__":
    path = generate_report()
    print(str(path))


