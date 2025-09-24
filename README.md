Smart Office Network Management System

Overview
This project simulates and manages a small office IT network. It tracks devices and users, assigns IPs and VLANs, monitors status and usage, logs events, and provides RBAC for admins vs regular users. It includes a CLI, sample data, and an event simulation script. Optional email alerts fall back to file logging if SMTP is not configured.

Highlights (IT/Networking skills demonstrated)
- IP management per VLAN (simple scheme: 10.<vlan>.0.X)
- VLAN-aware device tracking and status monitoring
- Event generation: disconnects, high bandwidth, unauthorized access attempts
- RBAC for admin-only operations
- Alerting on critical events (email or file)

Quickstart
1) Python 3.10+
2) Install deps:
   pip install -r requirements.txt
3) Initialize database and sample data:
   python -m smart_office.sample_data --init --seed
4) Explore CLI:
   python -m smart_office.cli --help | cat
   python -m smart_office.cli users list
   python -m smart_office.cli devices list
5) Run event simulator (press Ctrl+C to stop):
   python -m smart_office.simulate_events --interval 5

Configuration
Environment variables (optional):
- SMARTOFFICE_DB_PATH: SQLite file path (default: ./smart_office.db)
- SMARTOFFICE_ALERT_EMAIL_FROM: Sender email for SMTP
- SMARTOFFICE_ALERT_EMAIL_TO: Recipient email for alerts
- SMARTOFFICE_SMTP_HOST: SMTP server host
- SMARTOFFICE_SMTP_PORT: SMTP server port (default 587)
- SMARTOFFICE_SMTP_USER: SMTP username
- SMARTOFFICE_SMTP_PASS: SMTP password
- SMARTOFFICE_ALERT_FALLBACK_FILE: File to write alerts if email fails (default: ./alerts/alerts.log)

Project Structure
- smart_office/
  - __init__.py
  - config.py
  - db.py
  - rbac.py
  - network.py
  - alerts.py
  - cli.py
  - simulate_events.py
  - sample_data.py
- alerts/
  - alerts.log (generated on first alert)
- requirements.txt
- README.md

Data Model (SQLite)
- users(id, username, role, email, created_at)
- devices(id, hostname, device_type, ip_address, vlan_id, mac_address, location, status, usage_mbps, owner_user_id, last_seen, created_at)
- vlans(id, name, vlan_id, description)
- events(id, event_type, severity, message, device_id, user_id, created_at)

Safety Notes
This is a simulation/demo. It does not modify real network devices.

License
MIT


