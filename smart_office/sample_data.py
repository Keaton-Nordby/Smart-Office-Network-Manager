from __future__ import annotations

import argparse
from . import db


def seed() -> None:
    # Users
    existing = db.list_users()
    if not existing:
        db.add_user("admin", "admin", "admin@example.com")
        db.add_user("alice", "user", "alice@example.com")
        db.add_user("bob", "user", "bob@example.com")
    # VLANs
    if not db.list_vlans():
        db.add_vlan("Office", 10, "Workstations")
        db.add_vlan("Printers", 20, "Printers and MFDs")
        db.add_vlan("Infrastructure", 30, "Networking infra")
    # Devices
    if not db.list_devices():
        db.add_device("ws-001", "computer", None, None, None, "Floor1", 2)
        db.add_device("ws-002", "computer", None, None, None, "Floor1", 3)
        db.add_device("prn-01", "printer", None, None, None, "Floor1", None)
        db.add_device("rt-core", "router", None, None, None, "MDF", None)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--init", action="store_true")
    parser.add_argument("--seed", action="store_true")
    args = parser.parse_args()
    if args.init:
        db.db.initialize()
    if args.seed:
        seed()


if __name__ == "__main__":
    main()


