"""
Automation workflow for Google Play Store QA scenarios.

Phase-1 implementation focuses on:
    - Launching Play Store search for a given keyword.
    - Installing and opening the top result whenever possible.
    - Simulating engagement for configurable minutes.
    - Generating natural-language feedback using template snippets.

The automation relies on uiautomator2 for on-screen interactions and falls back
to descriptive errors when the dependency or UI elements are unavailable. This
keeps the pipeline testable while highlighting missing prerequisites clearly.
"""

from __future__ import annotations

import asyncio
import logging
import random
import time
from dataclasses import dataclass
from typing import Dict, List, Optional

from device_manager import DeviceManager
from utils.adb_helpers import (
    ensure_play_store_ready,
    force_stop,
    start_activity,
)
from utils.random_delay import blocking_delay

try:  # pragma: no cover - dependency installed later.
    import uiautomator2 as u2
except ImportError:  # pragma: no cover
    u2 = None  # type: ignore[assignment]

logger = logging.getLogger("testlab.playstore")


@dataclass
class PlayStoreConfig:
    """Convenience wrapper for Play Store task configuration."""

    engagement_minutes: int = 10
    review_templates: List[str] = None  # type: ignore[assignment]
    keyword: Optional[str] = None

    @classmethod
    def from_dict(cls, config: Dict, keyword: str) -> "PlayStoreConfig":
        data = config.get("playstore", {})
        templates = data.get(
            "review_templates",
            [
                "Testing build lag-free so far, UI feels responsive.",
                "Battery impact minimal during QA session, nice job!",
                "Smooth navigation; no crashes in our {duration} minute run.",
            ],
        )
        return cls(
            engagement_minutes=int(data.get("engagement_minutes", 10)),
            review_templates=templates,
            keyword=keyword or data.get("default_keyword", "productivity tools"),
        )

    def choose_review(self) -> str:
        """Return a review sentence with basic templating."""
        template = random.choice(self.review_templates)
        return template.format(duration=self.engagement_minutes)


class PlayStoreTestRunner:
    """Encapsulates the synchronous portion of the Play Store workflow."""

    def __init__(
        self,
        serial: str,
        config: PlayStoreConfig,
        manager: DeviceManager,
    ) -> None:
        self.serial = serial
        self.config = config
        self.manager = manager
        self.shell = manager.get_shell_executor(serial)
        self.device = None

    def run(self) -> Dict[str, str]:
        """
        Execute the workflow synchronously and return a result payload.
        """
        self._prepare_environment()
        self._launch_search()
        package_name = self._install_first_result()
        engagement_seconds = self._engage_application(package_name)
        review_text = self._leave_feedback(package_name)
        self._cleanup(package_name)
        return {
            "package": package_name or "unknown",
            "engagement_seconds": str(engagement_seconds),
            "review": review_text,
        }

    def _prepare_environment(self) -> None:
        """Validate prerequisites before interacting with UI."""
        if u2 is None:
            raise RuntimeError("uiautomator2 not installed. Install via `pip install uiautomator2`.")

        if not ensure_play_store_ready(self.shell):
            raise RuntimeError("Play Store package missing or disabled on device.")

        self.device = u2.connect_usb(self.serial)  # type: ignore[attr-defined]
        self.device.unlock()  # type: ignore[attr-defined]
        blocking_delay(0.5, 1.5)

    def _launch_search(self) -> None:
        """Open Play Store search results for the configured keyword."""
        query = self.config.keyword.replace(" ", "+")
        start_activity(
            self.shell,
            component="com.android.vending/com.google.android.finsky.activities.MainActivity",
        )
        blocking_delay(1.5, 2.5)
        self.device(text="Search for apps & games").click_exists(timeout=5)  # type: ignore[attr-defined]
        blocking_delay(0.5, 1.5)
        self.device.send_keys(self.config.keyword, clear=True)  # type: ignore[attr-defined]
        blocking_delay(0.3, 0.6)
        self.device.press("enter")  # type: ignore[attr-defined]
        blocking_delay(2.0, 3.0)

    def _install_first_result(self) -> Optional[str]:
        """Tap install on the first search result and return its package name."""
        self.device(scrollable=True).fling.vert.forward()  # type: ignore[attr-defined]
        blocking_delay(0.5, 1.0)
        card = self.device(className="android.view.ViewGroup", instance=1)  # type: ignore[attr-defined]
        if not card.exists(timeout=5):  # type: ignore[attr-defined]
            raise RuntimeError("Unable to locate first search result card.")
        install_button = card.child_by_text("Install", allow_scroll_search=False)  # type: ignore[attr-defined]
        if not install_button.exists:  # type: ignore[attr-defined]
            raise RuntimeError("Install button not visible on search result.")
        install_button.click()
        logger.debug("[%s] Install triggered.", self.serial)
        blocking_delay(4.0, 6.0)
        open_button = self.device(text="Open")  # type: ignore[attr-defined]
        open_button.wait(timeout=120.0)  # wait for installation to finish
        package_name = self._resolve_foreground_package()
        open_button.click()
        blocking_delay(3.0, 4.0)
        return package_name

    def _resolve_foreground_package(self) -> Optional[str]:
        """Fetch the package name currently in the foreground via dumpsys."""
        output = self.shell("dumpsys window windows | grep -E 'mCurrentFocus|mFocusedApp'")
        for line in output.splitlines():
            if "/" in line:
                return line.split("/")[-2].split()[-1].strip()
        return None

    def _engage_application(self, package_name: Optional[str]) -> int:
        """Simulate interacting with the application for QA."""
        duration_minutes = max(1, self.config.engagement_minutes)
        engagement_seconds = duration_minutes * 60
        start_time = time.time()
        end_time = start_time + engagement_seconds
        while time.time() < end_time:
            self.device.swipe_ext("up", scale=0.7)  # type: ignore[attr-defined]
            blocking_delay(1.5, 3.0)
            self.device.click(0.5, 0.7)  # type: ignore[attr-defined]
            blocking_delay(2.0, 4.0)
        logger.debug("[%s] Engagement loop complete for %s.", self.serial, package_name)
        return int(time.time() - start_time)

    def _leave_feedback(self, package_name: Optional[str]) -> str:
        """Open Play Store review dialog and submit generated feedback."""
        review_text = self.config.choose_review()
        force_stop(self.shell, package_name or "")
        start_activity(
            self.shell,
            component=f"com.android.vending/com.google.android.finsky.activities.MainActivity",
        )
        blocking_delay(2.0, 3.0)
        self.device.press("search")  # type: ignore[attr-defined]
        blocking_delay(0.5, 1.0)
        self.device.send_keys(package_name or "", clear=True)  # type: ignore[attr-defined]
        blocking_delay(0.5, 1.0)
        self.device.press("enter")  # type: ignore[attr-defined]
        blocking_delay(2.0, 3.0)
        self.device(text="Open").click_exists(timeout=10)  # type: ignore[attr-defined]
        blocking_delay(1.5, 2.5)
        self.device(descriptionContains="Rate this app").click_exists(timeout=10)  # type: ignore[attr-defined]
        blocking_delay(0.5, 1.0)
        self.device(descriptionContains="5 stars").click_exists(timeout=5)  # type: ignore[attr-defined]
        blocking_delay(0.3, 0.6)
        review_field = self.device(className="android.widget.EditText")  # type: ignore[attr-defined]
        review_field.set_text(review_text)
        blocking_delay(0.3, 0.6)
        self.device(text="Post").click_exists(timeout=5)  # type: ignore[attr-defined]
        blocking_delay(1.0, 2.0)
        return review_text

    def _cleanup(self, package_name: Optional[str]) -> None:
        """Return device to a neutral state post-test."""
        if package_name:
            force_stop(self.shell, package_name)
        force_stop(self.shell, "com.android.vending")
        self.device.press("home")  # type: ignore[attr-defined]
        blocking_delay(0.5, 1.0)


async def run_playstore_test(
    device_id: str,
    keyword: str,
    config: Dict,
    logger: logging.Logger,
) -> Dict[str, str]:
    """
    Async wrapper that coordinates the Play Store test for a single device.
    """
    manager = DeviceManager()
    if not manager.is_device_ready(device_id):
        logger.error("[%s] Device offline or ADB shell unresponsive.", device_id)
        return {
            "device": device_id,
            "status": "error",
            "details": "Device not ready for testing.",
        }

    playstore_config = PlayStoreConfig.from_dict(config, keyword)
    runner = PlayStoreTestRunner(device_id, playstore_config, manager)

    try:
        result_payload = await asyncio.to_thread(runner.run)
        logger.info("[%s] Play Store QA workflow finished.", device_id)
        return {
            "device": device_id,
            "status": "success",
            "details": result_payload,
        }
    except Exception as exc:  # pragma: no cover - defensive logging.
        logger.exception("[%s] Play Store workflow failed: %s", device_id, exc)
        return {
            "device": device_id,
            "status": "error",
            "details": str(exc),
        }
