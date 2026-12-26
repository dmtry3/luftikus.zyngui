# Widget for Luftikus: specification

- **Plugin**: Luftikus `<https://code.google.com/p/lkjb-plugins/luftikus>` (Effect / Mastering EQ)
- **Widget**: `zynthian_widget_luftikus` · UI URI `http://zynthian.org/plugins/zyngui/user/luftikus#luftikus` · user widget (`lv2-widgets`)
- **Bundle**: `luftikus.zyngui.lv2`
- **Repository**: `https://github.com/dmtry3/luftikus.zyngui`
- **License**: GPL-3.0-or-later
- **Catalog package**: `Widgets/Luftikus UI` (zynthian-packages PR: pending)

## Widget design
- **Base class**: `zyngui.zynthian_widget_touch.ZynthianTouchWidget` (`MULTI_INSTANCE = True`, `SHOW_ENCODER_BADGES = False`).
- **Sections**: `EQ` (interactive 6-band Maag EQ4 curve + Air Band frequency selector) + `Out` / automatic `More` fallback.
- **Header pills**: `KEEP`, `ANALOG`, `MASTER` toggles (drawn without mutating host `zctrl` metadata).
- **Navigation**: `Short UP/DOWN` steps subpages without wrapping; `Bold UP/DOWN` and `ALT+LEFT/RIGHT` jump sections; `LEFT/RIGHT` untouched for chain navigation.

## Open questions / release checklist
- [ ] Capture fresh 800×480 screenshot on Zynthian (`zyn_device.sh shot` → `zyn_device.sh package . <png>`) into `package/Art/zui_control_widget_luftikus.png`.

- **zynthian-packages PR**: https://github.com/zynthian/zynthian-packages/pull/36
