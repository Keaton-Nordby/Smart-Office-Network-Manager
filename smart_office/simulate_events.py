from __future__ import annotations

import argparse
import random
import time
from typing import Sequence

from . import db, alerts


EVENTS: Sequence[str] = (
    "device_disconnect",
    "high_bandwidth",
    "unauthorized_access",
)


def simulate_once() -> None:
    devices = db.list_devices()
    if not devices:
        return
    device = random.choice(devices)
    event = random.choice(EVENTS)
    if event == "device_disconnect":
        db.update_device_status(device["id"], "offline", 0.0)
        db.add_event("device_disconnect", "warning", f"{device['hostname']} went offline", device["id"], None)
    elif event == "high_bandwidth":
        usage = round(random.uniform(80.0, 950.0), 1)
        db.update_device_status(device["id"], "online", usage)
        db.add_event("high_bandwidth", "warning", f"{device['hostname']} {usage} Mbps", device["id"], None)
    elif event == "unauthorized_access":
        db.add_event("unauthorized_access", "critical", f"Unauthorized access attempt on {device['hostname']}", device["id"], None)
        alerts.send_alert(
            subject="CRITICAL: Unauthorized access",
            body=f"Device {device['hostname']} (id {device['id']}) reported unauthorized access.",
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulate random network events")
    parser.add_argument("--interval", type=int, default=5)
    args = parser.parse_args()
    while True:
        simulate_once()
        time.sleep(args.interval)


if __name__ == "__main__":
    main()


