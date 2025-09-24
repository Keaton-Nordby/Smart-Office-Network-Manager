from __future__ import annotations

import argparse
import sys
from typing import Any

from rich import box
from rich.console import Console
from rich.table import Table

from . import db, rbac, network, alerts


console = Console()


def table_from_rows(title: str, rows: list[Any]) -> Table:
    if not rows:
        t = Table(title=title, box=box.SIMPLE)
        t.add_column("info")
        t.add_row("No rows")
        return t
    first = rows[0]
    t = Table(title=title, box=box.SIMPLE)
    for k in first.keys():
        t.add_column(str(k))
    for row in rows:
        t.add_row(*[str(row[k]) for k in first.keys()])
    return t


def cmd_init_db(_: argparse.Namespace) -> None:
    db.db.initialize()
    console.print("Database initialized")


def cmd_users(args: argparse.Namespace) -> None:
    if args.action == "list":
        rows = db.list_users()
        console.print(table_from_rows("Users", rows))
    elif args.action == "add":
        rbac.require_admin(lambda **_: None)(acting_user=args.username)
        uid = db.add_user(args.username_to_add, args.role, args.email)
        console.print(f"Added user id={uid}")
    elif args.action == "del":
        rbac.require_admin(lambda **_: None)(acting_user=args.username)
        db.delete_user(args.user_id)
        console.print("Deleted user")
    elif args.action == "role":
        rbac.require_admin(lambda **_: None)(acting_user=args.username)
        db.update_user_role(args.user_id, args.role)
        console.print("Updated role")


def cmd_vlans(args: argparse.Namespace) -> None:
    if args.action == "list":
        console.print(table_from_rows("VLANs", db.list_vlans()))
    elif args.action == "add":
        rbac.require_admin(lambda **_: None)(acting_user=args.username)
        vid = db.add_vlan(args.name, args.vlan_id, args.description)
        console.print(f"Added VLAN id={vid}")


def cmd_devices(args: argparse.Namespace) -> None:
    if args.action == "list":
        console.print(table_from_rows("Devices", db.list_devices()))
    elif args.action == "add":
        rbac.require_admin(lambda **_: None)(acting_user=args.username)
        did = db.add_device(
            hostname=args.hostname,
            device_type=args.device_type,
            vlan_db_id=None,
            ip_address=None,
            mac_address=args.mac,
            location=args.location,
            owner_user_id=args.owner_user_id,
        )
        console.print(f"Added device id={did}")
    elif args.action == "del":
        rbac.require_admin(lambda **_: None)(acting_user=args.username)
        db.delete_device(args.device_id)
        console.print("Deleted device")
    elif args.action == "assign":
        rbac.require_admin(lambda **_: None)(acting_user=args.username)
        network.assign_network(args.device_id, args.vlan)
        console.print("Assigned IP and VLAN")
    elif args.action == "status":
        rbac.require_admin(lambda **_: None)(acting_user=args.username)
        db.update_device_status(args.device_id, args.status, args.usage)
        console.print("Updated status")


def cmd_events(args: argparse.Namespace) -> None:
    if args.action == "list":
        console.print(table_from_rows("Events", db.list_events(args.limit)))
    elif args.action == "add":
        rbac.require_admin(lambda **_: None)(acting_user=args.username)
        eid = db.add_event(args.event_type, args.severity, args.message, args.device_id, args.user_id)
        console.print(f"Added event id={eid}")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="smart-office")
    p.add_argument("--username", help="Acting username for RBAC", default="admin")

    sp = p.add_subparsers(dest="resource", required=True)

    p_init = sp.add_parser("initdb", help="Initialize database")
    p_init.set_defaults(func=cmd_init_db)

    p_users = sp.add_parser("users", help="Manage users")
    su = p_users.add_subparsers(dest="action", required=True)
    su.add_parser("list").set_defaults(func=cmd_users)
    pa = su.add_parser("add")
    pa.add_argument("username_to_add")
    pa.add_argument("role", choices=["admin", "user"])
    pa.add_argument("--email", default=None)
    pa.set_defaults(func=cmd_users)
    pd = su.add_parser("del")
    pd.add_argument("user_id", type=int)
    pd.set_defaults(func=cmd_users)
    pr = su.add_parser("role")
    pr.add_argument("user_id", type=int)
    pr.add_argument("role", choices=["admin", "user"])
    pr.set_defaults(func=cmd_users)

    p_vlans = sp.add_parser("vlans", help="Manage VLANs")
    sv = p_vlans.add_subparsers(dest="action", required=True)
    sv.add_parser("list").set_defaults(func=cmd_vlans)
    pv = sv.add_parser("add")
    pv.add_argument("name")
    pv.add_argument("vlan_id", type=int)
    pv.add_argument("--description", default=None)
    pv.set_defaults(func=cmd_vlans)

    p_devices = sp.add_parser("devices", help="Manage devices")
    sd = p_devices.add_subparsers(dest="action", required=True)
    sd.add_parser("list").set_defaults(func=cmd_devices)
    pda = sd.add_parser("add")
    pda.add_argument("hostname")
    pda.add_argument("device_type", choices=["computer", "printer", "router"])
    pda.add_argument("--mac", default=None)
    pda.add_argument("--location", default=None)
    pda.add_argument("--owner_user_id", type=int, default=None)
    pda.set_defaults(func=cmd_devices)
    pdd = sd.add_parser("del")
    pdd.add_argument("device_id", type=int)
    pdd.set_defaults(func=cmd_devices)
    pda2 = sd.add_parser("assign")
    pda2.add_argument("device_id", type=int)
    pda2.add_argument("vlan", type=int)
    pda2.set_defaults(func=cmd_devices)
    pds = sd.add_parser("status")
    pds.add_argument("device_id", type=int)
    pds.add_argument("status", choices=["online", "offline"])
    pds.add_argument("--usage", type=float, default=None)
    pds.set_defaults(func=cmd_devices)

    p_events = sp.add_parser("events", help="View or add events")
    se = p_events.add_subparsers(dest="action", required=True)
    pel = se.add_parser("list")
    pel.add_argument("--limit", type=int, default=100)
    pel.set_defaults(func=cmd_events)
    pea = se.add_parser("add")
    pea.add_argument("event_type")
    pea.add_argument("severity", choices=["info", "warning", "critical"])
    pea.add_argument("message")
    pea.add_argument("--device_id", type=int, default=None)
    pea.add_argument("--user_id", type=int, default=None)
    pea.set_defaults(func=cmd_events)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        args.func(args)
        return 0
    except PermissionError as e:
        console.print(f"[red]Permission denied:[/red] {e}")
        return 3
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())


