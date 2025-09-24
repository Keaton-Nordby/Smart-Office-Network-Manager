from __future__ import annotations

from ipaddress import IPv4Address
from typing import Optional

from . import db


def generate_ip_for_vlan(vlan_number: int) -> str:
    # Scheme: 10.<vlan>.0.X where X starts at 10 and increments
    base_prefix = f"10.{vlan_number}.0."
    existing = db.db.query(
        """
        SELECT ip_address FROM devices d
        JOIN vlans v ON v.id = d.vlan_id
        WHERE v.vlan_id = ? AND d.ip_address LIKE ?
        ORDER BY d.ip_address
        """,
        (vlan_number, base_prefix + "%"),
    )
    used_octets = set()
    for row in existing:
        try:
            ip = row["ip_address"]
            if ip and ip.startswith(base_prefix):
                used_octets.add(int(ip.split(".")[-1]))
        except Exception:
            continue
    for host in range(10, 250):
        if host not in used_octets:
            return base_prefix + str(host)
    raise RuntimeError("No available IPs in VLAN pool")


def assign_network(device_id: int, vlan_number: int) -> None:
    vlan = db.get_vlan_by_vlanid(vlan_number)
    if not vlan:
        raise ValueError("VLAN does not exist")
    ip = generate_ip_for_vlan(vlan_number)
    db.update_device_network(device_id, ip, vlan["id"])


