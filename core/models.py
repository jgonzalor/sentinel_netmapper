
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Dict, Optional


@dataclass
class Device:
    hostname: str
    ip: str
    vendor: str = "Unknown"
    model: str = "Unknown"
    role: str = "unknown"
    status: str = "unknown"
    management_port: Optional[int] = None
    reverse_dns: str = ""
    notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class Link:
    source: str
    target: str
    link: str = ""
    state: str = "unknown"
    notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
