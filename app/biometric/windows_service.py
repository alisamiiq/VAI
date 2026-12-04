"""Windows USB Fingerprint Service (architecture ready for hardware SDKs).

When a physical Windows Biometric Framework (WinBio) or vendor USB SDK
(DigitalPersona / ZKTeco / SecuGen) is connected, implement the capture loop
inside ``_capture_loop`` and set ``VAI_BIOMETRIC_PROVIDER=windows``.
"""
from __future__ import annotations

from app.biometric.interface import DeviceStatus, IBiometricService, ScanCallback, StatusCallback


class WindowsFingerprintService(IBiometricService):
    def __init__(self) -> None:
        self._status = DeviceStatus.DISCONNECTED

    @property
    def device_name(self) -> str:
        return "Windows USB Fingerprint Reader (WinBio)"

    @property
    def is_mock(self) -> bool:
        return False

    def status(self) -> DeviceStatus:
        return self._status

    def start_listening(self, on_scan: ScanCallback, on_status: StatusCallback | None = None) -> None:
        self._status = DeviceStatus.ERROR
        if on_status:
            on_status(DeviceStatus.ERROR, "No compatible USB fingerprint reader detected on Windows.")

    def stop_listening(self) -> None:
        self._status = DeviceStatus.DISCONNECTED

    def enroll(self, label: str = "") -> str:
        raise RuntimeError("No USB fingerprint reader is connected.")
