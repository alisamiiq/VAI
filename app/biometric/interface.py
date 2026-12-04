"""Hardware-independent biometric interface."""
from __future__ import annotations

import enum
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Callable


class DeviceStatus(str, enum.Enum):
    DISCONNECTED = "disconnected"
    READY = "ready"
    SCANNING = "scanning"
    ERROR = "error"


@dataclass(frozen=True)
class BiometricEvent:
    fingerprint_id: str
    quality: float = 0.98
    captured_at: datetime = field(default_factory=datetime.now)
    device_name: str = "Scanner"


ScanCallback = Callable[[BiometricEvent], None]
StatusCallback = Callable[[DeviceStatus, str], None]


class IBiometricService(ABC):
    """Contract implemented by both mock and real USB fingerprint services."""

    @property
    @abstractmethod
    def device_name(self) -> str: ...

    @property
    @abstractmethod
    def is_mock(self) -> bool: ...

    @abstractmethod
    def status(self) -> DeviceStatus: ...

    @abstractmethod
    def start_listening(self, on_scan: ScanCallback, on_status: StatusCallback | None = None) -> None: ...

    @abstractmethod
    def stop_listening(self) -> None: ...

    @abstractmethod
    def enroll(self, label: str = "") -> str:
        """Capture a new fingerprint template and return its unique ID."""
