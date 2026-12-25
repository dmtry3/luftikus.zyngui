"""Headless tests for luftikus.zyngui.lv2 using zynthian-ui's zynthian_widget_touch."""

import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "luftikus.zyngui.lv2"
ZYNTHIAN_UI_DIR = Path(
    os.environ.get("TOMITA_UI_DIR")
    or os.environ.get("ZYNTHIAN_UI_DIR")
    or str(ROOT.parent / "zynthian-ui")
)
WIDGET_CHECK_PATH = Path("/home/demetry/.gemini/config/skills/zynthian-lv2-plugin/scripts/widget_check.py")


def _load_modules():
    spec_t = importlib.util.spec_from_file_location(
        "zynthian_ui_test_touch", ZYNTHIAN_UI_DIR / "tests" / "test_widget_touch.py"
    )
    tmod = importlib.util.module_from_spec(spec_t)
    spec_t.loader.exec_module(tmod)
    touch_mod = tmod._install_fake_tk_and_base()

    cfg = sys.modules["zyngui.zynthian_gui_config"]
    custom_actions = [{} for _ in range(20)]
    custom_actions[14 - 4] = {"P": "ARROW_UP", "S": "", "B": ""}
    custom_actions[18 - 4] = {"P": "ARROW_DOWN", "S": "", "B": ""}
    custom_actions[17 - 4] = {"P": "ARROW_LEFT", "S": "", "B": ""}
    custom_actions[19 - 4] = {"P": "ARROW_RIGHT", "S": "", "B": ""}
    cfg.custom_switch_ui_actions = custom_actions

    spec_l = importlib.util.spec_from_file_location(
        "zynthian_widget_luftikus", BUNDLE / "zynthian_widget_luftikus.py"
    )
    lmod = importlib.util.module_from_spec(spec_l)
    sys.modules["zynthian_widget_luftikus"] = lmod
    spec_l.loader.exec_module(lmod)
    return tmod, touch_mod, lmod


def _make_luftikus_processor(tmod):
    cdict = {}

    def add(sym, **kw):
        cdict[sym] = tmod.FakeZCtrl(sym, **kw)

    add("gain_sub", value=0.5, vmin=0.0, vmax=1.0, default=0.5)
    add("gain_40", value=0.5, vmin=0.0, vmax=1.0, default=0.5)
    add("gain_160", value=0.5, vmin=0.0, vmax=1.0, default=0.5)
    add("gain_650", value=0.5, vmin=0.0, vmax=1.0, default=0.5)
    add("gain_2500", value=0.5, vmin=0.0, vmax=1.0, default=0.5)
    add("gain_high", value=0.25, vmin=0.0, vmax=1.0, default=0.0)
    add(
        "type_high",
        value=0.4,
        vmin=0.0,
        vmax=1.0,
        default=0.0,
        labels=["Off", "2.5k", "5k", "10k", "20k", "40k"],
        ticks=[0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
    )
    add("trim", value=0.5, vmin=0.0, vmax=1.0, default=0.5)
    add("keep_gain", value=0, is_toggle=True, labels=["Off", "On"], ticks=[0, 1])
    add("analog", value=1, is_toggle=True, labels=["Off", "On"], ticks=[0, 1])
    add("mastering", value=0, is_toggle=True, labels=["Off", "On"], ticks=[0, 1])
    add("bypass", value=0, is_toggle=True, labels=["Off", "On"], ticks=[0, 1])

    raw_screens = {}
    all_ctrls = list(cdict.values())
    for i in range(0, len(all_ctrls), 4):
        raw_screens[f"Raw {i // 4 + 1}"] = all_ctrls[i : i + 4]
    return tmod.FakeProcessor(cdict, raw_screens)


class LuftikusWidgetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmod, cls.touch_mod, cls.lmod = _load_modules()

    def _make(self):
        proc = _make_luftikus_processor(self.tmod)
        ctrl = self.tmod.FakeControlView(proc)
        w = self.lmod.zynthian_widget_luftikus(ctrl)
        w.width, w.height = 640, 400
        w.set_processor(proc)
        w.show()
        w.redraw()
        return proc, ctrl, w

    def test_inheritance_and_lifecycle(self):
        proc, ctrl, w = self._make()
        self.assertTrue(issubclass(self.lmod.zynthian_widget_luftikus, self.touch_mod.ZynthianTouchWidget))
        self.assertTrue(getattr(self.lmod.zynthian_widget_luftikus, "MULTI_INSTANCE", False))
        # Idle redraw must be a no-op
        before = len(w.widget_canvas.items)
        w.redraw()
        self.assertEqual(len(w.widget_canvas.items), before)
        # Teardown restores original screens
        w.hide()
        self.assertTrue(proc.ctrl_screens_dict)

    def test_navigation_and_sections(self):
        proc, ctrl, w = self._make()
        self.assertGreaterEqual(len(w._sections), 2)
        # Short DOWN steps subpage; Bold DOWN jumps section; LEFT/RIGHT (ALT off) returns False
        self.assertFalse(w.cuia_arrow_left())
        self.assertFalse(w.cuia_arrow_right())
        w.cuia_arrow_down()
        w.cuia_arrow_up()
        self.assertEqual(w.active_section_idx, 0)

    def test_widget_check_zero_failures(self):
        if not WIDGET_CHECK_PATH.is_file():
            self.skipTest("widget_check.py not found")
        res = subprocess.run(
            [
                sys.executable,
                str(WIDGET_CHECK_PATH),
                str(BUNDLE / "zynthian_widget_luftikus.py"),
                "--fixture",
                str(ROOT / "tests" / "widget_check_touch_fixture.py"),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, msg=res.stdout + "\n" + res.stderr)


if __name__ == "__main__":
    unittest.main()
