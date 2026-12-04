"""Mock biometric service for testing without a physical USB reader."""
from __future__ import annotations

import secrets
import threading

from app.biometric.interface import BiometricEvent, DeviceStatus, IBiometricService, ScanCallback, StatusCallback


class MockBiometricService(IBiometricService):
    def __init__(self) -> None:
        self._status = DeviceStatus.DISCONNECTED
        self._on_scan: ScanCallback | None = None
        self._on_status: StatusCallback | None = None
        self._lock = threading.Lock()

    @property
    def device_name(self) -> str:
        return "VAI Virtual Biometric Sensor"

    @property
    def is_mock(self) -> bool:
        return True

    def status(self) -> DeviceStatus:
        return self._status

    def start_listening(self, on_scan: ScanCallback, on_status: StatusCallback | None = None) -> None:
        with self._lock:
            self._on_scan = on_scan
            self._on_status = on_status
            self._status = DeviceStatus.READY
        if on_status:
            on_status(DeviceStatus.READY, "Virtual scanner ready")

    def stop_listening(self) -> None:
        with self._lock:
            self._on_scan = None
            cb = self._on_status
            self._on_status = None
            self._status = DeviceStatus.DISCONNECTED
        if cb:
            cb(DeviceStatus.DISCONNECTED, "Scanner paused")

    def enroll(self, label: str = "") -> str:
        return f"FP-{secrets.token_hex(4).upper()}"

    def simulate_scan(self, fingerprint_id: str) -> None:
        """Trigger a scan event as if a physical finger touched the sensor."""
        with self._lock:
            cb = self._on_scan
        if cb is not None:
            cb(BiometricEvent(fingerprint_id=fingerprint_id, quality=0.97, device_name=self.device_name))
