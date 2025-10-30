"""
Device manager responsible for discovering and tracking Android devices.

Phase-1 objectives:
    - Discover connected devices via the Android Debug Bridge (ADB) using ppadb.
    - Provide metadata for each device (serial, state, product).
    - Offer helper methods for selecting ready devices and running shell commands.

The implementation gracefully degrades when ADB or ppadb is unavailable (e.g.,
CI runs or machines without the Android platform tools). In those cases a mock
device list is returned so higher layers can still be exercised.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Dict, List, Optional

try:  # pragma: no cover - optional dependency during bootstrap.
    from ppadb.client import Client as AdbClient
except ImportError:  # pragma: no cover
    AdbClient = None  # type: ignore[assignment]

logger = logging.getLogger("testlab.device_manager")


@dataclass(frozen=True)
class DeviceInfo:
    """Lightweight record representing a device registered with ADB."""

    serial: str
    state: str = "unknown"
    product: Optional[str] = None
    model: Optional[str] = None
    device: Optional[str] = None


class DeviceManager:
    """
    Wrap ADB client interactions for listing and validating connected devices.

    Usage:
        manager = DeviceManager()
        devices = manager.list_devices()
        for info in devices:
            if manager.is_device_ready(info.serial):
                ...
    """

    def __init__(self, host: str = "127.0.0.1", port: int = 5037) -> None:
        self._host = host
        self._port = port
        self._client = self._create_adb_client()

    def _create_adb_client(self) -> Optional["AdbClient"]:
        """Instantiate the ppadb client when the dependency is installed."""
        if AdbClient is None:
            logger.warning("ppadb not installed; DeviceManager operating in mock mode.")
            return None
        try:
            client = AdbClient(self._host, self._port)
            logger.debug("Connected to ADB server at %s:%s", self._host, self._port)
            return client
        except Exception as exc:  # pragma: no cover - environment specific.
            logger.error("Failed to connect to ADB server: %s", exc)
            return None

    def list_devices(self) -> List[DeviceInfo]:
        """
        Return metadata for each device visible to ADB.

        Falls back to a deterministic mock list when the ADB client is missing.
        """
        if not self._client:
            logger.info("Returning mock devices; no ADB connection available.")
            return [DeviceInfo(serial=f"demo-device-{idx+1}", state="mock") for idx in range(3)]

        try:
            adb_devices = self._client.devices()  # type: ignore[attr-defined]
        except Exception as exc:  # pragma: no cover - depends on host setup.
            logger.error("ADB query failed: %s", exc)
            return []

        device_infos: List[DeviceInfo] = []
        for device in adb_devices:
            try:
                props: Dict[str, str] = device.get_properties()  # type: ignore[attr-defined]
            except Exception:  # pragma: no cover
                props = {}
            device_infos.append(
                DeviceInfo(
                    serial=device.get_serial_no(),  # type: ignore[attr-defined]
                    state=getattr(device, "status", "unknown"),
                    product=props.get("ro.product.name"),
                    model=props.get("ro.product.model"),
                    device=props.get("ro.product.device"),
                )
            )
        return device_infos

    def list_serials(self) -> List[str]:
        """Convenience wrapper returning only the serial numbers."""
        return [device.serial for device in self.list_devices()]

    def is_device_ready(self, serial: str) -> bool:
        """
        Check whether a given device is online and responsive to shell commands.
        """
        device = self._get_device(serial)
        if not device:
            return False
        try:
            response = device.shell("echo ping")  # type: ignore[attr-defined]
        except Exception as exc:  # pragma: no cover
            logger.error("[%s] Shell probe failed: %s", serial, exc)
            return False
        return "ping" in (response or "")

    def shell(self, serial: str, command: str) -> str:
        """
        Execute an ADB shell command on the target device.

        Raises RuntimeError if the device is not available.
        """
        device = self._get_device(serial)
        if not device:
            raise RuntimeError(f"Device {serial} not found or offline.")
        return device.shell(command)  # type: ignore[attr-defined]

    def _get_device(self, serial: str):
        """Return the raw ppadb device object when available."""
        if not self._client:
            logger.debug("Mock mode; no actual device object for %s.", serial)
            return None
        try:
            return self._client.device(serial)  # type: ignore[attr-defined]
        except Exception as exc:  # pragma: no cover
            logger.error("Failed to retrieve device %s: %s", serial, exc)
            return None

    def get_device(self, serial: str):
        """Public accessor for the underlying ppadb device object."""
        return self._get_device(serial)

    def get_shell_executor(self, serial: str):
        """
        Return a callable executing shell commands on the specified device.

        In mock mode this returns a stub that raises RuntimeError to ensure
        higher layers notice missing ADB connectivity.
        """
        device = self._get_device(serial)
        if not device:
            def _mock_shell(_: str) -> str:
                raise RuntimeError("Shell execution unavailable in mock mode.")

            return _mock_shell

        def _shell(command: str) -> str:
            return device.shell(command)  # type: ignore[attr-defined]

        return _shell
