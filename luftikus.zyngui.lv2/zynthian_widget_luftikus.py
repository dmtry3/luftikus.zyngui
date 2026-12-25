#!/usr/bin/python3
# -*- coding: utf-8 -*-
# ******************************************************************************
# Luftikus (Maag EQ4 Mastering EQ) Touch Widget for Zynthian (V5 800x480)
# Part of UI Synths (zynthian-ui-synths)
#
# Built on zyngui.zynthian_widget_touch.ZynthianTouchWidget:
#   - 2 top-level sections: EQ Bands (Low / Mid, High / Air) | Air & Master
#   - Automatic More fallback section (8-control Active-Quad) for remaining ports
#   - Header KEEP / ANALOG / MASTER LED toggle pills
#   - Live 6-band Maag EQ4 parallel frequency response curve (10Hz..40kHz)
#   - 6 touch-draggable EQ band nodes (10, 40, 160, 640, 2.5k, Air) with
#     focus_zctrl_page encoder rebinding & double-tap reset via reset_zctrl
#   - Discrete 5-frequency Air Band selector (2.5k / 5k / 10k / 20k / 40k)
# ******************************************************************************

import math
import re

from zyngui.zynthian_widget_touch import (
    TouchSection,
    TouchSubpage,
    ZynthianTouchWidget,
    format_zctrl_value,
    mix_hex,
    reset_zctrl,
    set_zctrl_norm,
    zctrl_norm,
    zctrl_set_enum_index,
)

MULTI_INSTANCE = True

EQ_ACCENT = "#4ea1f3"
MASTER_ACCENT = "#e5993e"
COL_AIR = "#38c99a"
KEEP_LED = "#4cc38a"
ANALOG_LED = "#e5993e"
MASTER_LED = "#9c88ff"

AIR_FREQS = [
    ("2.5k", 2500.0, 0.00),
    ("5k",   5000.0, 0.25),
    ("10k", 10000.0, 0.50),
    ("20k", 20000.0, 0.75),
    ("40k", 40000.0, 1.00),
]

BANDS = [
    ("gain_10_hz",   "10Hz",  10.0,   "#a78bfa"),
    ("gain_40_hz",   "40Hz",  40.0,   "#4ea1f3"),
    ("gain_160_hz",  "160",  160.0,   "#4cc38a"),
    ("gain_640_hz",  "640",  640.0,   "#e5b84b"),
    ("gain_2_5_khz", "2.5k", 2500.0,  "#e5993e"),
]

BIPOLAR_KEYS = {
    "gain_10_hz",
    "gain_40_hz",
    "gain_160_hz",
    "gain_640_hz",
    "gain_2_5_khz",
    "mastervol",
}

TOGGLE_KEYS = {"keep_gain", "analog", "mastering"}

WATCHED_KEYS = (
    "gain_10_hz",
    "gain_40_hz",
    "gain_160_hz",
    "gain_640_hz",
    "gain_2_5_khz",
    "gain_high",
    "type_high",
    "keep_gain",
    "analog",
    "mastering",
    "mastervol",
)


def _norm_key(name):
    return re.sub(r"[^a-z0-9]+", "_", str(name or "").strip().lower()).strip("_")


class zynthian_widget_luftikus(ZynthianTouchWidget):
    """Luftikus Maag EQ4 widget built on ZynthianTouchWidget."""

    MULTI_INSTANCE = True
    short_bold_cuias = ("arrow_up", "arrow_down")
    SHOW_ENCODER_BADGES = False
    SLIDER_CAP_STYLE = "round"

    def _enc_color(self, accent=None):
        return accent or self.pal["accent"]

    def __init__(self, parent):
        super().__init__(parent)
        self._ctrl_by_sym = {}
        self._ctrl_by_norm = {}
        self._zctrl_key_map = {}
        self._apply_luftikus_palette()

    def _apply_luftikus_palette(self):
        """Harmonized neutral graphite palette matched to the #3a424d encoder substrate."""
        self.pal = {
            "bg": "#1c2026",
            "panel": "#2c323b",
            "panel_hi": "#3a424d",
            "bevel": "#49525f",
            "lcd": "#0e1116",
            "border": "#444d59",
            "border_hi": "#687485",
            "cap": "#414a56",
            "cap_hi": "#9da8b8",
            "grid": "#232830",
            "track": "#161a20",
            "accent": EQ_ACCENT,
            "signal": COL_AIR,
            "amber": MASTER_ACCENT,
            "text": "#f2f5f8",
            "text_sub": "#c2cbd6",
            "dim": "#8591a1",
            "warn": MASTER_ACCENT,
            "error": "#f05a5a",
        }
        try:
            self.widget_canvas.configure(bg=self.pal["bg"])
        except Exception:
            pass

    # ------------------------------------------------------------------
    # Controller Resolution & Declarative Sections
    # ------------------------------------------------------------------

    def on_processor_changed(self, processor):
        self._ctrl_by_sym = {}
        self._ctrl_by_norm = {}
        self._zctrl_key_map = {}
        if not processor:
            return
        cdict = getattr(processor, "controllers_dict", None) or {}
        for sym, z in cdict.items():
            if z is None:
                continue
            self._ctrl_by_sym[sym] = z
            for cand in (sym, getattr(z, "symbol", ""), getattr(z, "name", ""), getattr(z, "short_name", "")):
                k = _norm_key(cand)
                if k:
                    self._ctrl_by_norm.setdefault(k, z)

        for k in WATCHED_KEYS:
            z = self._get_zctrl(k)
            if z is not None:
                self._zctrl_key_map[id(z)] = k

    def _get_zctrl(self, sym):
        if not self.processor:
            return None
        z = self._ctrl_by_sym.get(sym)
        if z is not None:
            return z
        return self._ctrl_by_norm.get(_norm_key(sym))

    def _sym_key(self, zctrl):
        if zctrl is None:
            return ""
        mapped = self._zctrl_key_map.get(id(zctrl))
        if mapped:
            return mapped
        return _norm_key(getattr(zctrl, "symbol", "") or getattr(zctrl, "name", ""))

    def _resolve_items(self, items):
        ctrls = []
        for key, short_lbl in items:
            z = self._get_zctrl(key)
            if z is not None:
                z.short_name = short_lbl
                ctrls.append(z)
        return ctrls

    def build_sections(self):
        eq_low_mid = self._resolve_items([
            ("gain_10_hz",  "10Hz Sub"),
            ("gain_40_hz",  "40Hz Low"),
            ("gain_160_hz", "160Hz"),
            ("gain_640_hz", "640Hz"),
        ])
        eq_high_air = self._resolve_items([
            ("gain_2_5_khz", "2.5kHz"),
            ("gain_high",    "Air Gain"),
            ("type_high",    "Air Freq"),
            ("mastervol",    "Master"),
        ])
        master_mode = self._resolve_items([
            ("keep_gain", "Keep Gain"),
            ("analog",    "Analog"),
            ("mastering", "Mastering"),
            ("mastervol", "Master"),
        ])

        sections = []
        eq_subs = []
        if eq_low_mid:
            eq_subs.append(TouchSubpage(
                title="EQ: Low/Mid",
                controls=eq_low_mid,
                label="Low / Mid",
                meta={"section": "EQ Bands", "bank": 0},
            ))
        if eq_high_air:
            eq_subs.append(TouchSubpage(
                title="EQ: High/Air",
                controls=eq_high_air,
                label="High / Air",
                meta={"section": "EQ Bands", "bank": 1},
            ))
        if eq_subs:
            sections.append(TouchSection("EQ Bands", EQ_ACCENT, eq_subs))

        if master_mode:
            sections.append(TouchSection("Air & Master", MASTER_ACCENT, [
                TouchSubpage(
                    title="Master: Mode",
                    controls=master_mode,
                    label="Mode",
                    meta={"section": "Air & Master", "bank": 0},
                )
            ]))
        return sections

    # ------------------------------------------------------------------
    # Metadata-Driven dB Math, Formatting & Discrete Air Freq Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _db_bounds(z, fallback_min, fallback_max):
        if z is not None:
            try:
                vmin = float(getattr(z, "value_min", 0.0))
                vmax = float(getattr(z, "value_max", 1.0))
                if vmax > vmin and (vmax - vmin) > 1.5:
                    return vmin, vmax
            except Exception:
                pass
        return float(fallback_min), float(fallback_max)

    def _db_from_zctrl(self, z, fallback_min, fallback_max):
        lo, hi = self._db_bounds(z, fallback_min, fallback_max)
        return lo + zctrl_norm(z) * (hi - lo)

    def _bipolar_center(self, z, key):
        fb = (-12.0, 12.0) if key == "mastervol" else (-10.0, 10.0)
        lo, hi = self._db_bounds(z, fb[0], fb[1])
        if lo < 0.0 < hi:
            return -lo / (hi - lo)
        return 0.5

    def _fmt_db(self, z, fallback_min, fallback_max):
        if z is None:
            return "--"
        if getattr(z, "labels", None) and hasattr(z, "get_value2label"):
            try:
                lbl = str(z.get_value2label() or "").strip()
                if lbl:
                    return lbl
            except Exception:
                pass
        if hasattr(z, "get_value2label"):
            try:
                lbl = str(z.get_value2label() or "").strip()
                if lbl and any(ch.isalpha() for ch in lbl):
                    return lbl
            except Exception:
                pass
        lo, hi = self._db_bounds(z, fallback_min, fallback_max)
        db = lo + zctrl_norm(z) * (hi - lo)
        if lo >= 0.0:
            return f"+{db:.1f}dB"
        return f"{db:+.1f}dB"

    def _fmt_control(self, z, key):
        if key == "gain_high":
            return self._fmt_db(z, 0.0, 10.0)
        if key == "mastervol":
            return self._fmt_db(z, -12.0, 12.0)
        if key in BIPOLAR_KEYS:
            return self._fmt_db(z, -10.0, 10.0)
        return format_zctrl_value(z)

    @staticmethod
    def _has_indexed_enum(z, min_labels=2):
        if z is None:
            return False
        labels = getattr(z, "labels", None) or []
        if len(labels) < min_labels:
            return False
        ticks = getattr(z, "ticks", None)
        if ticks and len(ticks) == len(labels):
            return True
        try:
            vmin = float(getattr(z, "value_min", 0.0))
            vmax = float(getattr(z, "value_max", 1.0))
            return vmin <= 0.0 and vmax >= float(len(labels) - 1)
        except Exception:
            return False

    @classmethod
    def _air_idx(cls, z):
        if z is None:
            return 0
        if cls._has_indexed_enum(z, 5) and hasattr(z, "get_value2index"):
            try:
                idx = z.get_value2index()
                if idx is not None:
                    return max(0, min(4, int(idx)))
            except Exception:
                pass
        return max(0, min(4, int(round(zctrl_norm(z) * 4.0))))

    @classmethod
    def _set_air_idx(cls, z, idx):
        if z is None:
            return
        idx = max(0, min(4, int(idx)))
        if cls._has_indexed_enum(z, 5):
            zctrl_set_enum_index(z, idx)
        else:
            set_zctrl_norm(z, idx / 4.0)

    # ------------------------------------------------------------------
    # State Snapshot & Interaction Hooks
    # ------------------------------------------------------------------

    def state_snapshot(self):
        return (
            super().state_snapshot(),
            tuple(round(zctrl_norm(self._get_zctrl(k)), 4) for k in WATCHED_KEYS),
        )

    def _apply_drag(self, target, x, y):
        kind, payload = target
        if kind == "eq_node":
            z = self._get_zctrl(payload["key"])
            if z is not None:
                db = ((payload["mid_y"] - y) / max(1.0, payload["gh"] * 0.48)) * payload["db_span"]
                fb = (0.0, 10.0) if not payload["bipolar"] else (-10.0, 10.0)
                lo, hi = self._db_bounds(z, fb[0], fb[1])
                if hi > lo:
                    n = max(0.0, min(1.0, (db - lo) / (hi - lo)))
                    set_zctrl_norm(z, n)
            return
        super()._apply_drag(target, x, y)

    def on_custom_press(self, kind, payload, event):
        if kind == "air_freq":
            z = self._get_zctrl("type_high")
            if z is not None:
                self.focus_zctrl_page(z)
                self._set_air_idx(z, int(payload))
            return True

        if kind == "air_step":
            z = self._get_zctrl("type_high")
            if z is not None:
                self.focus_zctrl_page(z)
                self._set_air_idx(z, (self._air_idx(z) + int(payload)) % len(AIR_FREQS))
            return True

        if kind == "air_pick":
            z = self._get_zctrl("type_high")
            if z is not None:
                self.focus_zctrl_page(z)
                labels = getattr(z, "labels", None) or []
                items = [str(x) for x in labels[:5]] if len(labels) >= 5 else [a[0] for a in AIR_FREQS]
                self.open_picker(
                    "Air Freq",
                    items,
                    self._air_idx(z),
                    lambda idx, _z=z: self._set_air_idx(_z, idx),
                    accent=COL_AIR,
                )
            return True

        if kind == "eq_nodes":
            nodes = payload.get("nodes") or []
            if not nodes:
                return False
            best = min(
                nodes,
                key=lambda nd: abs(event.x - nd["x"]) + 0.35 * abs(event.y - nd["y"]),
            )
            k = best["key"]
            z = self._get_zctrl(k)
            if z is not None:
                self.focus_zctrl_page(z)
            if self._check_double_tap(("eq_node", k)):
                reset_zctrl(z)
                return True
            self._drag_target = (
                "eq_node",
                {
                    "key": k,
                    "bipolar": best["bipolar"],
                    "mid_y": payload["mid_y"],
                    "gh": payload["gh"],
                    "db_span": payload["db_span"],
                },
            )
            self._apply_drag(self._drag_target, event.x, event.y)
            return True

        return False

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------

    def _draw_air_freq_card(self, x0, y0, x1, y1, zctrl, label=None, accent=None, enc_idx=None):
        """Discrete 5-step Air Freq card fallback when host lacks scalePoint labels."""
        c = self.widget_canvas
        accent = accent or COL_AIR
        lbl = label if label is not None else getattr(zctrl, "short_name", None) or "Air Freq"
        air_idx = self._air_idx(zctrl)
        labels = getattr(zctrl, "labels", None) or []
        val_txt = str(labels[air_idx]) if len(labels) >= 5 else AIR_FREQS[air_idx][0]

        self.draw_card(x0, y0, x1, y1, active=(enc_idx is not None), accent=accent, enc_idx=enc_idx)
        cw = x1 - x0
        ch = max(0.0, y1 - y0)
        narrow = cw < 110.0
        pad = 6 if narrow else 10
        lbl_x0 = self._enc_label_x0(x0, pad, enc_idx)
        h = max(36.0, ch)
        compact = h < 68.0
        if ch < 38.0:
            btn_h = max(10.0, min(20.0, ch * 0.48))
            hdr_off = 12.0
            top = y0 + 2.0
            lbl_y = top + 5.5
            lbl_fsz = 9
            cnt_fsz = 8
            bot_margin = 3.0
        else:
            btn_h = max(20.0, min(38.0, h * 0.44))
            hdr_off = 20.0 if compact else 26.0
            block_h = hdr_off + btn_h
            top = y0 + max(4.0, (h - block_h) * 0.5)
            lbl_y = top + (7.0 if compact else 9.0)
            lbl_fsz = 11 if h >= 80 else 10
            cnt_fsz = 9
            bot_margin = 4.0 if compact else 7.0

        c.create_text(
            lbl_x0,
            lbl_y,
            text=lbl,
            fill=self.pal["text"],
            anchor="w",
            font=self.fit_font(lbl, max(20, (x1 - lbl_x0) * 0.68), lbl_fsz, bold=True),
        )
        cnt = f"{air_idx + 1} / {len(AIR_FREQS)}"
        c.create_text(
            x1 - pad,
            lbl_y,
            text=cnt,
            fill=self.pal["dim"],
            anchor="e",
            font=self.fit_font(cnt, 52, cnt_fsz),
        )

        by1 = max(y0 + 2.0, y1 - bot_margin)
        by0 = min(by1 - 10.0, top + hdr_off) if (by1 - (y0 + 2.0)) >= 10.0 else min(by1, top + hdr_off)
        by1 = min(by1, by0 + btn_h)
        min_sw = 16.0 if narrow else 24.0
        btn_gap = 2 if narrow else 4
        step_w = max(min_sw, min(42.0, cw * 0.18))
        self.draw_pill(x0 + pad, by0, x0 + pad + step_w, by1, "◀", False, accent, "air_step", -1)
        self.draw_pill(x1 - pad - step_w, by0, x1 - pad, by1, "▶", False, accent, "air_step", 1)
        mx0 = x0 + pad + step_w + btn_gap
        mx1 = max(mx0 + 14.0, x1 - pad - step_w - btn_gap)
        c.create_rectangle(mx0, by0, mx1, by1, fill=self.pal["panel"], outline=self.pal["border"], width=1)
        bevel = self.pal.get("bevel")
        if bevel:
            by_bev = min(by1, by0 + 1)
            c.create_line(mx0 + 1, by_bev, mx1 - 1, by_bev, fill=bevel, width=1)
        disp = f"{val_txt} ▾"
        c.create_text(
            (mx0 + mx1) * 0.5,
            (by0 + by1) * 0.5,
            text=disp,
            fill=accent,
            font=self.fit_font(disp, max(12 if narrow else 18, mx1 - mx0 - 6), 11, bold=True),
        )
        self.add_hitbox(mx0, by0, mx1, by1, "air_pick", {"zctrl": zctrl})
        if zctrl is not None and zctrl not in self._drawn_zctrls:
            self._drawn_zctrls.append(zctrl)

    def _draw_bottom_grid(self, x0, y0, x1, y1, accent):
        zctrls = self.get_active_zctrls()
        if not zctrls:
            return
        gap = 6
        n = min(4, len(zctrls))
        cw = (x1 - x0 - gap) * 0.5
        ch = (y1 - y0 - gap) * 0.5
        for enc_idx, z in enumerate(zctrls[:4]):
            col_i = enc_idx % 2
            row_i = enc_idx // 2
            cx0 = x0 + col_i * (cw + gap)
            cy0 = y0 + row_i * (ch + gap)
            cx1 = cx0 + cw
            cy1 = cy0 + ch
            if n == 1:
                cx0, cy0, cx1, cy1 = x0, y0, x1, y1
            elif n == 2:
                cy0, cy1 = y0, y1
            elif n == 3 and enc_idx == 2:
                cx0, cx1 = x0, x1

            sym = self._sym_key(z)
            lbl = getattr(z, "short_name", None) or getattr(z, "name", "")
            if sym in BIPOLAR_KEYS:
                self.draw_bipolar_slider(
                    cx0, cy0, cx1, cy1, z,
                    label=lbl,
                    accent=accent,
                    enc_idx=enc_idx,
                    fmt=lambda _z, _s=sym: self._fmt_control(_z, _s),
                    center=self._bipolar_center(z, sym),
                )
            elif sym == "gain_high":
                self.draw_slider(
                    cx0, cy0, cx1, cy1, z,
                    label=lbl,
                    accent=COL_AIR,
                    enc_idx=enc_idx,
                    fmt=lambda _z: self._fmt_db(_z, 0.0, 10.0),
                )
            elif sym == "type_high":
                self._draw_air_freq_card(cx0, cy0, cx1, cy1, z, label=lbl, accent=COL_AIR, enc_idx=enc_idx)
            elif sym in TOGGLE_KEYS:
                self.draw_toggle(cx0, cy0, cx1, cy1, z, label=lbl, accent=accent, enc_idx=enc_idx)
            else:
                self.draw_auto_control(cx0, cy0, cx1, cy1, z, accent=accent, enc_idx=enc_idx)

    def draw_frame(self):
        w, h = self.width, self.height
        if w < 80 or h < 60:
            return
        pad = 6
        gap = 6
        hdr_h = self.header_height()

        z_keep = self._get_zctrl("keep_gain")
        z_ana = self._get_zctrl("analog")
        z_mst = self._get_zctrl("mastering")
        keep_on = zctrl_norm(z_keep) >= 0.5
        ana_on = zctrl_norm(z_ana) >= 0.5
        mst_on = zctrl_norm(z_mst) >= 0.5

        show_pills = w >= 240
        if show_pills:
            sw = max(24, min(72, int(w * 0.105)))
            sgap = 4
            rw = 3 * sw + 2 * sgap
            rx0 = w - pad - rw
            tabs_x1 = max(pad + 32, rx0 - gap)
        else:
            tabs_x1 = w - pad

        if self._sections:
            n_sec = max(1, len(self._sections))
            min_tw = min(68.0, max(24.0, (tabs_x1 - pad - 4 - 4 * (n_sec - 1)) / n_sec))
            self.draw_header_tabs(
                pad, pad, tabs_x1, pad + hdr_h,
                gap=4,
                min_tab_w=min_tw,
            )

        if show_pills:
            self.draw_led_pill(
                rx0, pad, rx0 + sw, pad + hdr_h,
                "KEEP", keep_on, KEEP_LED,
                "toggle" if z_keep is not None else None,
                {"zctrl": z_keep} if z_keep is not None else None,
            )
            self.draw_led_pill(
                rx0 + sw + sgap, pad, rx0 + 2 * sw + sgap, pad + hdr_h,
                "ANALOG", ana_on, ANALOG_LED,
                "toggle" if z_ana is not None else None,
                {"zctrl": z_ana} if z_ana is not None else None,
            )
            self.draw_led_pill(
                rx0 + 2 * (sw + sgap), pad, w - pad, pad + hdr_h,
                "MASTER", mst_on, MASTER_LED,
                "toggle" if z_mst is not None else None,
                {"zctrl": z_mst} if z_mst is not None else None,
            )

        body_y0 = pad + hdr_h + gap
        if self.is_fallback_page:
            self.draw_fallback_page(pad, body_y0, w - pad, h - pad)
        else:
            self.draw_custom_body(pad, body_y0, w - pad, h - pad)

    def draw_custom_body(self, x0, y0, x1, y1):
        if not (0 <= self.active_section_idx < len(self._sections)):
            self.draw_fallback_page(x0, y0, x1, y1)
            return
        c = self.widget_canvas
        sec = self._sections[self.active_section_idx]
        accent = sec.accent or self.pal["accent"]
        gap = 6
        avail_h = max(40.0, y1 - y0)

        cur_y = y0
        if len(sec.subpages) > 1:
            sub_h = max(24, min(38, int(avail_h * 0.11)))
            min_sw = min(56.0, max(20.0, (x1 - x0 - 16) / max(1, len(sec.subpages)) - 4))
            self.draw_subpage_bar(x0, cur_y, x1, cur_y + sub_h, gap=4, min_tab_w=min_sw)
            cur_y += sub_h + gap

        # Row 2: 5-Frequency Air Band Selector
        rem_h = max(24.0, y1 - cur_y)
        r2_h = max(22, min(34, int(rem_h * 0.12)))
        z_type = self._get_zctrl("type_high")
        if z_type is not None and z_type not in self._drawn_zctrls:
            self._drawn_zctrls.append(z_type)
        air_idx = self._air_idx(z_type)

        lbl_w = max(26, min(52, int((x1 - x0) * 0.10)))
        c.create_rectangle(x0, cur_y, x0 + lbl_w, cur_y + r2_h, fill=self.pal["panel"], outline=self.pal["border"], width=1)
        c.create_text(
            x0 + lbl_w * 0.5, cur_y + r2_h * 0.5,
            text="AIR", fill=COL_AIR,
            font=self.fit_font("AIR", max(16, lbl_w - 6), 11, bold=True),
        )
        ax0 = x0 + lbl_w + gap
        aw = max(12.0, (x1 - ax0 - 4 * gap) / 5.0)
        for i, (albl, _, _) in enumerate(AIR_FREQS):
            px0 = ax0 + i * (aw + gap)
            self.draw_pill(px0, cur_y, px0 + aw, cur_y + r2_h, albl, i == air_idx, COL_AIR, "air_freq", i)

        # Bottom 2x2 encoder-bound parameter grid
        vy0 = cur_y + r2_h + gap
        after_r2 = max(20.0, y1 - vy0)
        bot_h = max(72, min(136, int(after_r2 * 0.42)))
        bot_y0 = max(vy0 + 24, y1 - bot_h)

        # Main 6-Band Interactive Mastering EQ Curve
        vy1 = bot_y0 - gap
        if vy1 - vy0 < 56:
            bot_y0 = vy0
        else:
            c.create_rectangle(x0, vy0, x1, vy1, fill=self.pal["lcd"], outline=self.pal["border_hi"], width=1)
            gx0 = x0 + 28
            gx1 = max(gx0 + 12, x1 - 12)
            gy0 = vy0 + 18
            gy1 = vy1 - 16
            gw = max(12.0, gx1 - gx0)
            gh = max(8.0, gy1 - gy0)
            mid_y = (gy0 + gy1) * 0.5

            keep_on = zctrl_norm(self._get_zctrl("keep_gain")) >= 0.5
            ana_on = zctrl_norm(self._get_zctrl("analog")) >= 0.5
            mst_on = zctrl_norm(self._get_zctrl("mastering")) >= 0.5

            badges = []
            if mst_on:
                badges.append("MASTER ±0.5dB")
            if ana_on:
                badges.append("ANALOG")
            if keep_on:
                badges.append("AUTO-GAIN")
            b_str = f" [{' · '.join(badges)}]" if badges else ""
            hdr_t = f"Luftikus 6-Band EQ{b_str}  (Drag nodes · 2xTap resets)"
            c.create_text(
                x0 + 8, vy0 + 9,
                text=hdr_t, anchor="w", fill=self.pal["dim"],
                font=self.fit_font(hdr_t, max(24, (x1 - x0) - 16), 10, bold=True),
            )

            # Read all 6 band gains using metadata-driven bounds
            b_dbs = []
            for k, _, _, _ in BANDS:
                z = self._get_zctrl(k)
                if z is not None and z not in self._drawn_zctrls:
                    self._drawn_zctrls.append(z)
                b_dbs.append(self._db_from_zctrl(z, -10.0, 10.0))

            z_air = self._get_zctrl("gain_high")
            if z_air is not None and z_air not in self._drawn_zctrls:
                self._drawn_zctrls.append(z_air)
            air_db = self._db_from_zctrl(z_air, 0.0, 10.0)
            air_hz = AIR_FREQS[air_idx][1]

            max_abs = max([10.0, abs(air_db)] + [abs(d) for d in b_dbs])
            db_span = max(12.5, max_abs * 1.1)

            f_min, f_max = 8.0, 45000.0
            log_span = math.log(f_max / f_min)

            def hz_to_x(hz):
                hz_c = max(f_min, min(f_max, hz))
                return gx0 + (math.log(hz_c / f_min) / log_span) * gw

            def db_to_y(db):
                db_c = max(-db_span, min(db_span, db))
                return mid_y - (db_c / db_span) * (gh * 0.48)

            # Always draw all 9 horizontal guides so RetainedCanvas item count stays constant
            minor_col = self.pal["grid"] if mst_on else self.pal["lcd"]
            for db in (10, 7.5, 5, 2.5, -2.5, -5, -7.5, -10):
                y = db_to_y(db)
                is_major = (db % 5 == 0)
                c.create_line(
                    gx0, y, gx1, y,
                    fill=self.pal["grid"] if is_major else minor_col,
                    dash=(2, 4),
                )
                if is_major:
                    c.create_text(
                        gx0 - 4, y,
                        text=f"{int(db):+d}",
                        anchor="e", fill=self.pal["dim"],
                        font=self.fit_font(f"{int(db):+d}", 22, 8),
                    )
            # Zero-dB axis drawn on top
            c.create_line(gx0, mid_y, gx1, mid_y, fill=self.pal["border"], dash=(3, 4))
            c.create_text(gx0 - 4, mid_y, text="0", anchor="e", fill=self.pal["dim"], font=self.fit_font("0", 22, 8))

            for f_hz, flbl in ((10, "10"), (40, "40"), (160, "160"), (640, "640"), (2500, "2.5k"), (10000, "10k"), (40000, "40k")):
                fx = hz_to_x(f_hz)
                c.create_line(fx, gy0, fx, gy1, fill=self.pal["grid"], dash=(2, 4))
                c.create_text(fx, gy1 + 8, text=flbl, fill=self.pal["dim"], font=self.fit_font(flbl, 28, 8))

            pts, pts_air = [], []
            poly = [gx0, mid_y]
            for i in range(81):
                t = i / 80.0
                f = f_min * ((f_max / f_min) ** t)
                db = 0.0
                for idx, (_, _, fc, _) in enumerate(BANDS):
                    oct_d = math.log2(max(1e-4, f / fc))
                    if idx == 0:
                        db += b_dbs[idx] / (1.0 + math.exp(oct_d * 1.8))
                    else:
                        db += b_dbs[idx] * math.exp(-(oct_d ** 2) / 1.45)
                oct_a = math.log2(max(1e-4, f / (air_hz * 0.55)))
                a_contrib = air_db / (1.0 + math.exp(-oct_a * 2.0))
                db_tot = max(-db_span, min(db_span, db + a_contrib))
                px = gx0 + t * gw
                py = db_to_y(db_tot)
                pts.extend([px, py])
                poly.extend([px, py])
                pts_air.extend([px, db_to_y(a_contrib)])
            poly.extend([gx1, mid_y])

            curve_col = MASTER_ACCENT if ana_on else EQ_ACCENT
            c.create_polygon(poly, fill=mix_hex(curve_col, self.pal["lcd"], 0.80), outline="")
            c.create_line(
                pts_air,
                fill=COL_AIR if air_db > 0.2 else self.pal["lcd"],
                width=1.6, dash=(3, 3),
            )
            c.create_line(pts, fill=curve_col, width=2.6)

            node_list = []
            for idx, (k, _, fc, col) in enumerate(BANDS):
                nx = hz_to_x(fc)
                ny = db_to_y(b_dbs[idx])
                c.create_line(nx, mid_y, nx, ny, fill=col, width=1.8)
                c.create_oval(nx - 9, ny - 9, nx + 9, ny + 9, fill=col, outline=self.pal["text"], width=1.8)
                node_list.append({"key": k, "x": nx, "y": ny, "bipolar": True})

            ax = hz_to_x(air_hz)
            ay = db_to_y(air_db)
            c.create_line(ax, mid_y, ax, ay, fill=COL_AIR, width=2.0)
            c.create_oval(ax - 10, ay - 10, ax + 10, ay + 10, fill=COL_AIR, outline=self.pal["text"], width=1.8)
            c.create_text(ax, ay, text="A", fill=self.pal["lcd"], font=self.fit_font("A", 14, 9, bold=True))
            node_list.append({"key": "gain_high", "x": ax, "y": ay, "bipolar": False})

            self.add_hitbox(x0, vy0, x1, vy1, "eq_nodes", {
                "gy0": gy0, "gy1": gy1, "mid_y": mid_y, "gh": gh,
                "db_span": db_span, "nodes": node_list,
            })

        self._draw_bottom_grid(x0, bot_y0, x1, y1, accent)
