# Smart Office Network Manager

**Smart Office Network Manager** is a Python project that simulates and manages an office IT environment. It tracks devices, users, and VLANs, monitors device status and network usage, logs network events, and triggers alerts for critical incidents. The system provides a CLI, a live web dashboard, and HTML reports for audits and stakeholder visibility.

---

## **Key Features**

### Asset & Network Management
- Track computers, printers, routers, and users.
- Assign VLAN-aware IP addresses automatically without conflicts.
- Monitor device status (online/offline) and usage (Mbps).

### Event Logging & Simulation
- Logs events like device disconnects, high bandwidth usage, and unauthorized access.
- Event simulator generates realistic bursts of network activity for testing.

### Alerts & Notification
- Critical events trigger alerts via email if SMTP is configured; otherwise, they are logged to `alerts/alerts.log`.

### Role-Based Access Control (RBAC)
- Admin-only actions for safe management.
- Non-admin users cannot perform sensitive operations like adding VLANs or assigning IPs.

### Interfaces
- **CLI:** Manage users, devices, VLANs, and events.
- **Web dashboard:** FastAPI + Jinja2 shows live device status and recent events.
- **Reports:** Generates HTML snapshots for audits and stakeholder review.

---

## **Technical Highlights**

- **Python 3.x** backend with modular design.
- **SQLite** database for storing users, devices, VLANs, and events.
- **VLAN-aware IP assignment** ensuring no address collisions.
- **Simulation scripts** for realistic network incidents.
- **Alerts system** with fallback to file logging.
- **RBAC enforcement** for operational safety.
- **Extensible design**: easily integrates real telemetry or additional monitoring tools.

---

## **Real-World Impact**

- Demonstrates core IT/network operations: asset tracking, VLAN/IP management, monitoring, and alerting.
- Provides operational visibility and accountability for network administrators.
- Allows testing of incident response workflows in a safe, simulated environment.
- Prepares for real-world network security and monitoring challenges.

---

## **Getting Started**

### Install dependencies
```bash
pip install -r requirements.txt

