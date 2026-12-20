"""Virtual Xbox 360 controllers backed by ViGEmBus (via vgamepad).

If the driver or the vgamepad package is missing, a simulated controller is
used instead so the web UI can still be tested; the server prints a warning.
"""

import logging

log = logging.getLogger("gamepad.controller")

try:
    import vgamepad as vg  # noqa: F401

    _VG_IMPORT_ERROR = None
except Exception as exc:  # ImportError, or driver-not-found at import time
    vg = None
    _VG_IMPORT_ERROR = exc


class BaseController:
    simulated = False

    def __init__(self, on_rumble):
        self.on_rumble = on_rumble  # callable(large: int, small: int), thread-safe

    def apply(self, buttons, lt, rt, lx, ly, rx, ry):
        raise NotImplementedError

    def neutral(self):
        self.apply(0, 0, 0, 0, 0, 0, 0)

    def close(self):
        pass


class ViGEmController(BaseController):
    def __init__(self, on_rumble):
        super().__init__(on_rumble)
        self.pad = vg.VX360Gamepad()
        self._last = None
        self.pad.register_notification(callback_function=self._notify)

    def _notify(self, client, target, large_motor, small_motor, led_number, user_data):
        # Called on a ViGEm thread when a game sets rumble.
        self.on_rumble(int(large_motor), int(small_motor))

    def apply(self, buttons, lt, rt, lx, ly, rx, ry):
        state = (buttons, lt, rt, lx, ly, rx, ry)
        if state == self._last:
            return
        self._last = state
        r = self.pad.report
        r.wButtons = buttons
        r.bLeftTrigger = lt
        r.bRightTrigger = rt
        r.sThumbLX = lx
        r.sThumbLY = ly
        r.sThumbRX = rx
        r.sThumbRY = ry
        self.pad.update()

    def close(self):
        try:
            self.neutral()
            self.pad.unregister_notification()
        except Exception:
            pass
        # vgamepad removes the virtual device in __del__
        del self.pad


class SimulatedController(BaseController):
    simulated = True

    def __init__(self, on_rumble):
        super().__init__(on_rumble)
        self._last_buttons = 0

    def apply(self, buttons, lt, rt, lx, ly, rx, ry):
        if buttons != self._last_buttons:
            log.debug("sim buttons=%04x lt=%d rt=%d", buttons, lt, rt)
            self._last_buttons = buttons


_driver_ok = None


def driver_status():
    """(ok: bool, message: str)"""
    global _driver_ok
    if vg is None:
        return False, f"vgamepad tidak bisa di-load: {_VG_IMPORT_ERROR}"
    if _driver_ok is None:
        try:
            probe = vg.VX360Gamepad()
            del probe
            _driver_ok = True
        except Exception as exc:
            _driver_ok = False
            return False, f"ViGEmBus driver tidak ditemukan: {exc}"
    return (True, "ViGEmBus OK") if _driver_ok else (False, "ViGEmBus driver tidak ditemukan")


def reset_driver_status():
    """Forget the cached probe (e.g. right after installing the driver)."""
    global _driver_ok
    _driver_ok = None


def create_controller(on_rumble, force_sim=False) -> BaseController:
    if not force_sim and driver_status()[0]:
        return ViGEmController(on_rumble)
    return SimulatedController(on_rumble)
