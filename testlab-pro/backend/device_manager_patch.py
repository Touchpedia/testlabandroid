from adbutils import adb
from typing import List, Dict

def list_devices() -> List[Dict]:
    devices = []
    for d in adb.device_list():
        try:
            state = d.get_state() if hasattr(d, "get_state") else "unknown"
            devices.append({
                "serial": d.serial,
                "state": state,
                "model": d.prop.get("ro.product.model", "unknown"),
                "brand": d.prop.get("ro.product.brand", "unknown"),
                "version": d.prop.get("ro.build.version.release", "unknown")
            })
        except Exception as e:
            devices.append({"serial": d.serial, "error": str(e)})
    return devices
