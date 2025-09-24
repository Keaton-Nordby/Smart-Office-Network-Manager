from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, Iterator, Optional

from . import config


@dataclass
class Database:
    db_path: Path

    def __post_init__(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def initialize(self) -> None:
        with self.connect() as conn:
            cur = conn.cursor()
            cur.executescript(
                """
                PRAGMA journal_mode=WAL;
                CREATE TABLE IF NOT EXISTS users (
                  id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE NOT NULL,
                  role TEXT NOT NULL CHECK(role IN ('admin','user')),
                  email TEXT,
                  created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS vlans (
                  id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  vlan_id INTEGER NOT NULL UNIQUE,
                  description TEXT
                );

                CREATE TABLE IF NOT EXISTS devices (
                  id INTEGER PRIMARY KEY AUTOINCREMENT,
                  hostname TEXT NOT NULL,
                  device_type TEXT NOT NULL CHECK(device_type IN ('computer','printer','router')),
                  ip_address TEXT,
                  vlan_id INTEGER,
                  mac_address TEXT,
                  location TEXT,
                  status TEXT NOT NULL DEFAULT 'offline' CHECK(status IN ('online','offline')),
                  usage_mbps REAL NOT NULL DEFAULT 0.0,
                  owner_user_id INTEGER,
                  last_seen TEXT,
                  created_at TEXT NOT NULL,
                  FOREIGN KEY(vlan_id) REFERENCES vlans(id),
                  FOREIGN KEY(owner_user_id) REFERENCES users(id)
                );

                CREATE TABLE IF NOT EXISTS events (
                  id INTEGER PRIMARY KEY AUTOINCREMENT,
                  event_type TEXT NOT NULL,
                  severity TEXT NOT NULL CHECK(severity IN ('info','warning','critical')),
                  message TEXT NOT NULL,
                  device_id INTEGER,
                  user_id INTEGER,
                  created_at TEXT NOT NULL,
                  FOREIGN KEY(device_id) REFERENCES devices(id),
                  FOREIGN KEY(user_id) REFERENCES users(id)
                );
                """
            )

    # Basic helpers
    def execute(self, sql: str, params: Iterable[Any] = ()) -> int:
        with self.connect() as conn:
            cur = conn.execute(sql, tuple(params))
            return cur.lastrowid or 0

    def query(self, sql: str, params: Iterable[Any] = ()) -> list[sqlite3.Row]:
        with self.connect() as conn:
            cur = conn.execute(sql, tuple(params))
            return list(cur.fetchall())


db = Database(config.DB_PATH)


def now_iso() -> str:
    return datetime.utcnow().isoformat(timespec="seconds") + "Z"


# Users
def add_user(username: str, role: str, email: str | None = None) -> int:
    return db.execute(
        "INSERT INTO users(username, role, email, created_at) VALUES (?,?,?,?)",
        (username, role, email, now_iso()),
    )


def list_users() -> list[sqlite3.Row]:
    return db.query("SELECT * FROM users ORDER BY id")


def update_user_role(user_id: int, role: str) -> None:
    db.execute("UPDATE users SET role=? WHERE id=?", (role, user_id))


def delete_user(user_id: int) -> None:
    db.execute("DELETE FROM users WHERE id=?", (user_id,))


# VLANs
def add_vlan(name: str, vlan_id: int, description: str | None = None) -> int:
    return db.execute(
        "INSERT INTO vlans(name, vlan_id, description) VALUES (?,?,?)",
        (name, vlan_id, description),
    )


def list_vlans() -> list[sqlite3.Row]:
    return db.query("SELECT * FROM vlans ORDER BY vlan_id")


def get_vlan_by_vlanid(vlan_id: int) -> Optional[sqlite3.Row]:
    rows = db.query("SELECT * FROM vlans WHERE vlan_id=?", (vlan_id,))
    return rows[0] if rows else None


# Devices
def add_device(
    hostname: str,
    device_type: str,
    vlan_db_id: Optional[int],
    ip_address: Optional[str],
    mac_address: Optional[str],
    location: Optional[str],
    owner_user_id: Optional[int],
) -> int:
    return db.execute(
        """
        INSERT INTO devices(hostname, device_type, vlan_id, ip_address, mac_address, location, status, usage_mbps, owner_user_id, last_seen, created_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?)
        """,
        (
            hostname,
            device_type,
            vlan_db_id,
            ip_address,
            mac_address,
            location,
            "offline",
            0.0,
            owner_user_id,
            None,
            now_iso(),
        ),
    )


def list_devices() -> list[sqlite3.Row]:
    return db.query(
        """
        SELECT d.*, v.vlan_id AS vlan_number, v.name AS vlan_name, u.username AS owner_username
        FROM devices d
        LEFT JOIN vlans v ON v.id = d.vlan_id
        LEFT JOIN users u ON u.id = d.owner_user_id
        ORDER BY d.id
        """
    )


def update_device_status(device_id: int, status: str, usage_mbps: float | None = None) -> None:
    if usage_mbps is None:
        db.execute("UPDATE devices SET status=?, last_seen=? WHERE id=?", (status, now_iso(), device_id))
    else:
        db.execute(
            "UPDATE devices SET status=?, usage_mbps=?, last_seen=? WHERE id=?",
            (status, usage_mbps, now_iso(), device_id),
        )


def update_device_network(device_id: int, ip_address: Optional[str], vlan_db_id: Optional[int]) -> None:
    db.execute("UPDATE devices SET ip_address=?, vlan_id=? WHERE id=?", (ip_address, vlan_db_id, device_id))


def delete_device(device_id: int) -> None:
    db.execute("DELETE FROM devices WHERE id=?", (device_id,))


# Events
def add_event(event_type: str, severity: str, message: str, device_id: Optional[int] = None, user_id: Optional[int] = None) -> int:
    return db.execute(
        "INSERT INTO events(event_type, severity, message, device_id, user_id, created_at) VALUES (?,?,?,?,?,?)",
        (event_type, severity, message, device_id, user_id, now_iso()),
    )


def list_events(limit: int = 100) -> list[sqlite3.Row]:
    return db.query(
        "SELECT * FROM events ORDER BY id DESC LIMIT ?",
        (limit,),
    )


