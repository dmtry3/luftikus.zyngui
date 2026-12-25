"""widget_check.py fixture for ZynthianTouchWidget trial widgets (luftikus, ripplerx)."""

import importlib.util
import os
from pathlib import Path
import sys


def _find_ui_dir():
    cands = [
        os.environ.get("TOMITA_UI_DIR"),
        os.environ.get("ZYNTHIAN_UI_DIR"),
        str(Path(__file__).resolve().parents[2] / "zynthian-ui"),
        "/home/demetry/projects/zynthian-ui",
        os.path.expanduser("~/Zynthian/zynthian-ui"),
    ]
    for d in cands:
        if d and os.path.isfile(os.path.join(d, "zyngui", "zynthian_widget_touch.py")):
            return d
    raise RuntimeError("Could not locate zynthian-ui/zyngui/zynthian_widget_touch.py")


def _install_touch_module():
    cfg = sys.modules.get("zyngui.zynthian_gui_config")
    pkg = sys.modules.get("zyngui")
    if cfg is not None:
        if not hasattr(cfg, "color_warn"):
            cfg.color_warn = "#ffd43b"
        if hasattr(cfg, "zyngui") and not hasattr(cfg.zyngui, "alt_mode"):
            cfg.zyngui.alt_mode = False
    if "zyngui.zynthian_widget_touch" not in sys.modules:
        ui_dir = _find_ui_dir()
        tpath = os.path.join(ui_dir, "zyngui", "zynthian_widget_touch.py")
        spec = importlib.util.spec_from_file_location("zyngui.zynthian_widget_touch", tpath)
        tmod = importlib.util.module_from_spec(spec)
        sys.modules["zyngui.zynthian_widget_touch"] = tmod
        spec.loader.exec_module(tmod)
        if pkg is not None:
            pkg.zynthian_widget_touch = tmod


_install_touch_module()


def _luftikus_ports():
    ports = [
        ("gain_10_hz", "10Hz Sub", -10.0, 10.0, 0.0, False, False, None, None, "EQ"),
        ("gain_40_hz", "40Hz Low", -10.0, 10.0, 0.0, False, False, None, None, "EQ"),
        ("gain_160_hz", "160Hz", -10.0, 10.0, 0.0, False, False, None, None, "EQ"),
        ("gain_640_hz", "640Hz", -10.0, 10.0, 0.0, False, False, None, None, "EQ"),
        ("gain_2_5_khz", "2.5kHz", -10.0, 10.0, 0.0, False, False, None, None, "EQ"),
        ("gain_high", "Air Gain", 0.0, 10.0, 0.0, False, False, None, None, "Air"),
        ("type_high", "Air Freq", 0, 4, 2, True, False, ["2.5k", "5k", "10k", "20k", "40k"], [0, 1, 2, 3, 4], "Air"),
        ("mastervol", "Master", -12.0, 12.0, 0.0, False, False, None, None, "Master"),
        ("keep_gain", "Keep Gain", 0, 1, 0, True, True, None, None, "Master"),
        ("analog", "Analog", 0, 1, 0, True, True, None, None, "Master"),
        ("mastering", "Mastering", 0, 1, 0, True, True, None, None, "Master"),
        ("lv2_enabled", "Enabled", 0, 1, 1, True, True, None, None, "Master"),
    ]
    return [
        {
            "symbol": sym, "name": name, "min": vmin, "max": vmax, "def": vdef,
            "integer": is_int, "toggled": is_tog, "log": False, "trigger": False,
            "labels": labels, "ticks": ticks, "group": grp,
        }
        for sym, name, vmin, vmax, vdef, is_int, is_tog, labels, ticks, grp in ports
    ]


def _ripplerx_ports():
    res_models = [
        "String", "Beam", "Squared", "Membrane", "Plate", "Drumhead",
        "Marimba", "OpenTube", "ClosTube", "Marimba2", "Bell", "Djembe",
    ]
    partial_labels = ["4", "8", "16", "32", "64", "1", "2"]
    mallet_types = [
        (0, "Impulse"), (11, "User"), (12, "Click 1"), (13, "Click 2"),
        (14, "Click 3"), (15, "Click 4"), (16, "Click 5"), (17, "Click 6"),
        (18, "Blip"), (19, "Blop"), (20, "Metal 1"), (21, "Metal 2"),
        (22, "Wood"), (23, "Strike"), (24, "Perc 1"), (25, "Perc 2"),
    ]

    specs = [
        ("a_on", "Res A", 0, 1, 1, True, True, ["Off", "On"], [0, 1], "Couple"),
        ("b_on", "Res B", 0, 1, 0, True, True, ["Off", "On"], [0, 1], "Couple"),
        ("couple", "Coupling", 0, 1, 0, True, False, ["A+B", "A>B"], [0, 1], "Couple"),
        ("ab_mix", "A+B Mix", 0.0, 1.0, 0.5, False, False, None, None, "Couple"),
        ("ab_split", "A>B Split", 0.0, 1.0, 0.0, False, False, None, None, "Couple"),
        ("gain", "Res Gain", -24.0, 24.0, 0.0, False, False, None, None, "Couple"),
        ("stereoizer", "Stereo", 0, 1, 0, True, True, ["Off", "On"], [0, 1], "Couple"),
        ("reuse_voices", "Reuse Vc", 0, 1, 0, True, True, ["Off", "On"], [0, 1], "Couple"),
        ("fadeout_repeats", "Fade Rpt", 0, 1, 0, True, True, ["Off", "On"], [0, 1], "Couple"),
        ("bend_range", "PB Range", 0, 24, 2, True, False, None, None, "Couple"),
        ("mallet_type", "Mallet", 0, 25, 0, True, False, [l for _, l in mallet_types], [v for v, _ in mallet_types], "Mallet"),
        ("mallet_mix", "Mallet Mix", 0.0, 1.0, 0.8, False, False, None, None, "Mallet"),
        ("mallet_stiff", "Stiff", 100.0, 5000.0, 600.0, False, False, None, None, "Mallet"),
        ("mallet_pitch", "Pitch", -24, 24, 0, True, False, None, None, "Mallet"),
        ("mallet_filter", "Filter", -1.0, 1.0, 0.0, False, False, None, None, "Mallet"),
        ("mallet_res", "Resonance", 0.0, 1.0, 0.8, False, False, None, None, "Mallet"),
        ("mallet_ktrack", "KeyTrack", 0.0, 1.0, 0.0, False, False, None, None, "Mallet"),
        ("noise_mix", "Noise Mix", 0.0, 1.0, 0.2, False, False, None, None, "Noise"),
        ("noise_filter_mode", "Flt Mode", 0, 2, 0, True, False, ["LP", "BP", "HP"], [0, 1, 2], "Noise"),
        ("noise_filter_freq", "Flt Freq", 20.0, 20000.0, 1000.0, False, False, None, None, "Noise"),
        ("noise_filter_q", "Flt Q", 0.5, 10.0, 1.0, False, False, None, None, "Noise"),
        ("noise_res", "Res Send", 0.0, 1.0, 0.5, False, False, None, None, "Noise"),
        ("noise_att", "Attack", 1.0, 20000.0, 10.0, False, False, None, None, "Noise"),
        ("noise_dec", "Decay", 1.0, 20000.0, 200.0, False, False, None, None, "Noise"),
        ("noise_sus", "Sustain", 0.0, 1.0, 0.0, False, False, None, None, "Noise"),
        ("noise_rel", "Release", 1.0, 20000.0, 100.0, False, False, None, None, "Noise"),
        ("noise_att_ten", "Att Tens", -1.0, 1.0, 0.4, False, False, None, None, "Noise"),
        ("noise_dec_ten", "Dec Tens", -1.0, 1.0, 0.4, False, False, None, None, "Noise"),
        ("noise_rel_ten", "Rel Tens", -1.0, 1.0, 0.4, False, False, None, None, "Noise"),
        ("noise_osc", "Noise DC", 0.0, 1.0, 0.0, False, False, None, None, "Noise"),
    ]
    for p in ("a", "b"):
        P = p.upper()
        specs.extend([
            (f"{p}_model", f"{P} Model", 0, 11, 0, True, False, res_models, list(range(12)), f"Res{P}"),
            (f"{p}_partials", f"{P} Partials", 0, 6, 2, True, False, partial_labels, list(range(7)), f"Res{P}"),
            (f"{p}_ratio", f"{P} Ratio", 0.1, 10.0, 1.0, False, False, None, None, f"Res{P}"),
            (f"{p}_radius", f"{P} Radius", 0.0, 1.0, 0.5, False, False, None, None, f"Res{P}"),
            (f"{p}_coarse", f"{P} Coarse", -24, 24, 0, True, False, None, None, f"Res{P}"),
            (f"{p}_fine", f"{P} Fine", -100, 100, 0, True, False, None, None, f"Res{P}"),
            (f"{p}_cut", f"{P} LowCut", -1.0, 1.0, 0.0, False, False, None, None, f"Res{P}"),
            (f"{p}_rel", f"{P} Release", 0.001, 1.0, 0.1, False, False, None, None, f"Res{P}"),
            (f"{p}_decay", f"{P} Decay", 0.01, 100.0, 1.5, False, False, None, None, f"Res{P}"),
            (f"{p}_damp", f"{P} Material", -1.0, 1.0, 0.0, False, False, None, None, f"Res{P}"),
            (f"{p}_tone", f"{P} Tone", -1.0, 1.0, 0.0, False, False, None, None, f"Res{P}"),
            (f"{p}_hit", f"{P} HitPos", 0.0, 1.0, 0.25, False, False, None, None, f"Res{P}"),
            (f"{p}_inharm", f"{P} Inharm", 0.0, 1.0, 0.0, False, False, None, None, f"Res{P}"),
        ])
    for vk in (
        "vel_a_decay", "vel_a_hit", "vel_a_damp", "vel_a_tone", "vel_a_inharm",
        "vel_b_decay", "vel_b_hit", "vel_b_damp", "vel_b_tone", "vel_b_inharm",
        "vel_mallet_mix", "vel_mallet_stiff", "vel_mallet_res", "vel_noise_mix",
        "vel_noise_res", "vel_noise_freq", "vel_noise_q",
        "vel_noise_att", "vel_noise_dec", "vel_noise_sus", "vel_noise_rel",
    ):
        specs.append((vk, vk, -1.0, 1.0, 0.0, False, False, None, None, "VelMod"))
    specs.extend([
        ("extra_host_1", "Extra 1", 0.0, 1.0, 0.5, False, False, None, None, "More"),
        ("extra_host_2", "Extra 2", 0, 1, 0, True, True, ["Off", "On"], [0, 1], "More"),
    ])
    return [
        {
            "symbol": sym if sym.startswith("extra_") else f"ripplerx_{sym}",
            "name": name, "min": vmin, "max": vmax, "def": vdef,
            "integer": is_int, "toggled": is_tog, "log": False, "trigger": False,
            "labels": labels, "ticks": ticks, "group": grp,
        }
        for sym, name, vmin, vmax, vdef, is_int, is_tog, labels, ticks, grp in specs
    ]


def _init_proc_screens(proc):
    ctrls = list(proc.controllers_dict.values())
    proc.ctrl_screens_dict = {
        f"Raw {i // 4 + 1}": ctrls[i:i + 4] for i in range(0, len(ctrls), 4)
    } or {"Main": []}
    proc.engine.get_custom_gui_allow = lambda: True


def setup(h):
    _install_touch_module()
    if len(h.ports) <= 4:
        if h.name == "luftikus":
            h.ports = _luftikus_ports()
        elif h.name == "ripplerx":
            h.ports = _ripplerx_ports()
        if h.ports:
            h.processors.clear()
            h.cfg.zyngui.chain_manager.chains.clear()
            h.cfg.zyngui.chain_manager.processors.clear()
            h.processor = h.add_processor()

    _init_proc_screens(h.processor)

    if not getattr(h, "_touch_orig_add_processor", None):
        orig_add = h.add_processor
        h._touch_orig_add_processor = orig_add

        def wrapped_add_processor(proc_id=None, eng_code="JV/test"):
            proc = orig_add(proc_id=proc_id, eng_code=eng_code)
            _init_proc_screens(proc)
            return proc

        h.add_processor = wrapped_add_processor

    def fill_list():
        proc = h.processor
        h.view.list_data = [
            (0, idx, title, proc, idx)
            for idx, title in enumerate(proc.ctrl_screens_dict.keys())
        ]
        if h.view.list_data:
            select(min(proc.current_screen_index, len(h.view.list_data) - 1))

    def select(index):
        if not h.view.list_data:
            return
        idx = max(0, min(len(h.view.list_data) - 1, int(index)))
        row = h.view.list_data[idx]
        proc = h.processor
        proc.current_screen_index = row[4]
        h.view.zcontrollers = list(proc.ctrl_screens_dict.get(row[2], []))
        h.view.screen_processor = proc
        h.view.screen_info = (proc, h.view.zcontrollers)

    h.view.get_alt_mode = lambda: bool(getattr(h.cfg.zyngui, "alt_mode", False))
    h.view.get_current_processor = lambda: h.processor
    h.view.list_data = []
    h.view.fill_list = fill_list
    h.view.select = select
    h.get_screens = lambda proc: list(proc.ctrl_screens_dict.values()) or [[]]
    fill_list()
