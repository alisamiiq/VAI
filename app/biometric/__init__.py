"""Biometric hardware abstraction layer.

Attendance logic only talks to ``IBiometricService``. Swapping
``MockBiometricService`` for ``WindowsFingerprintService`` (or any USB SDK
wrapper) requires zero changes to the attendance workflow.
"""
from app.biometric.interface import BiometricEvent, DeviceStatus, IBiometricService
from app.biometric.mock_service import MockBiometricService
from app.biometric.windows_service import WindowsFingerprintService

__all__ = ["BiometricEvent", "DeviceStatus", "IBiometricService", "MockBiometricService", "WindowsFingerprintService"]
