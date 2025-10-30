"""
Helper utilities wrapping common ADB shell interactions.

These abstractions keep the higher-level automation flows focused on QA logic
instead of raw shell command strings. All helpers accept a callable that
executes shell commands, making it easy to plug in either the real DeviceManager
or mock versions during tests.
"""

from __future__ import annotations

import json
import logging
from typing import Callable, Dict, Optional

ShellExecutor = Callable[[str], str]
logger = logging.getLogger("testlab.adb_helpers")


def get_device_properties(shell: ShellExecutor) -> Dict[str, str]:
    """
    Query key build properties from the device.

    Uses `getprop` to retrieve common identifiers useful during test selection
    and reporting (model, brand, build fingerprint, etc.).
    """
    props = {
        "ro.product.model": "",
        "ro.product.manufacturer": "",
        "ro.build.version.release": "",
        "ro.build.version.sdk": "",
        "ro.serialno": "",
    }
    for key in props.keys():
        try:
            props[key] = shell(f"getprop {key}").strip()
        except Exception as exc:  # pragma: no cover
            logger.warning("Failed to read %s: %s", key, exc)
            props[key] = ""
    return props


def ensure_play_store_ready(shell: ShellExecutor) -> bool:
    """
    Make sure the Play Store package exists and can be launched.
    """
    try:
        output = shell("pm list packages com.android.vending")
    except Exception as exc:  # pragma: no cover
        logger.error("Play Store package query failed: %s", exc)
        return False
    return "com.android.vending" in output


def start_activity(shell: ShellExecutor, component: str) -> bool:
    """
    Launch an Android activity via `am start`.
    """
    try:
        result = shell(f"am start -n {component}")
    except Exception as exc:  # pragma: no cover
        logger.error("Failed to start %s: %s", component, exc)
        return False
    return "Error" not in result


def force_stop(shell: ShellExecutor, package: str) -> None:
    """
    Stop a package, ignoring any errors (useful during cleanup).
    """
    try:
        shell(f"am force-stop {package}")
    except Exception as exc:  # pragma: no cover
        logger.debug("Force-stop warning for %s: %s", package, exc)


def dump_window_hierarchy(shell: ShellExecutor, path: str) -> Optional[Dict]:
    """
    Capture the current UI hierarchy to a given device path and return it.

    Useful for quick verification without a full uiautomator2 session.
    """
    try:
        shell(f"uiautomator dump {path}")
        payload = shell(f"cat {path}")
    except Exception as exc:  # pragma: no cover
        logger.error("UI dump failed: %s", exc)
        return None
    try:
        return json.loads(payload)
    except json.JSONDecodeError:
        # Some Android versions output XML; in that case we return None and let
        # the caller handle parsing differently.
        return None
