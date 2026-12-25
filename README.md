# Luftikus UI

Touch mastering EQ widget for the **Luftikus** LV2 plugin (`https://code.google.com/p/lkjb-plugins/luftikus`): a `zyngui:widget` extension bundle (`luftikus.zyngui.lv2`), installed in `/zynthian/zynthian-plugins/lv2-widgets`.

## Highlights
- Built on `zyngui.zynthian_widget_touch.ZynthianTouchWidget` (`RetainedCanvas`, `state_snapshot()`, zero idle redraws).
- Interactive 6-band Maag EQ4 frequency response curve + Air Band selector + `KEEP` / `ANALOG` / `MASTER` header pills.
- Full Zynthianic navigation (`Short UP/DOWN` across subpages, `Bold UP/DOWN` and `ALT+LEFT/RIGHT` across sections, `Short SELECT + Encoder 4` direct page picker, `LEFT/RIGHT` untouched for chain navigation).
- Automatic `More` fallback section for any remaining parameters and clean `ctrl_screens_dict` teardown.

## Installation
Copy `luftikus.zyngui.lv2` into `/zynthian/zynthian-plugins/lv2-widgets/` and touch `/zynthian/config/lv2.stamp`.

## Testing
```bash
ZYNTHIAN_UI_DIR=/home/demetry/projects/zynthian-ui python3 -m unittest discover -s tests -v
```

## License
GPL-3.0-or-later. See [LICENSE](LICENSE).
