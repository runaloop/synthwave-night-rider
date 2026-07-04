import Toybox.Lang;
import Toybox.Graphics;

// All face tuning in one place: colours, fonts, row positions, geometry.
// tools/preview.py mirrors these values — keep them in sync.
module Style {

    // Simulator demo values for empty fields (no sensors/complications there);
    // stripped from release builds, so never shipped to the watch.
    (:debug) const SIM_DEMO = true;
    (:release) const SIM_DEMO = false;

    // System font for all data fields. FONT_XTINY digits are ~29 px tall on
    // the fr970 (FONT_TINY is ~37 px and reads ~30% wider).
    const FIELD_FONT = Graphics.FONT_XTINY;

    // -- colours ------------------------------------------------------------
    const ACCENT    = 0xFF55FF;   // weekday token, alarm + weather glyphs
    const GRAD_TOP  = 0xED09D0;   // main gradient: pink at the top ...
    const GRAD_BOT  = 0x04CFF9;   // ... to turquoise at the bottom
    const FROST_TOP = 0xADFFFF;   // field numbers: pale ice at glyph tops ...
    const FROST_BOT = 0x04CFF9;   // ... to turquoise at the baseline

    // -- row centres, as a fraction of screen height -------------------------
    const Y_TOP_BOX = 0.126;      // top icon pill
    const Y_TOP_ROW = 0.231;      // steps | weekday | heart rate
    const Y_DATE    = 0.326;      // date line (alarm + weather flank it)
    const Y_CAL     = 0.687;      // active calories
    const Y_BOT_ROW = 0.767;      // battery | flame | sunset
    const Y_BOT_BOX = 0.874;      // bottom icon pill

    // -- status glyph centres on the date row, fraction of screen width ------
    const X_ALARM   = 0.142;
    const X_WEATHER = 0.858;

    // Vertical nudge for the alarm/weather glyphs, px. Field text is centred
    // by its full font box, whose descent pushes the digit ink above the row
    // centre; raise the icons to sit on the ink band.
    const STATUS_DY = -3;

    // -- icon pill boxes ------------------------------------------------------
    const BOX_W    = 122;
    const BOX_H    = 54;
    const BOX_RAD  = 27;          // full pill (BOX_H / 2)
    const BOX_PEN  = 4;
    const ICON_GAP = 12;          // between the two icons in a box

    // gap between a flank number and the row's centre token
    const CENTER_GAP = 64;

    // -- bezel ring -----------------------------------------------------------
    const RING_DOTS    = 60;
    const RING_INSET   = 8;       // dot centre radius = cx - RING_INSET
    const RING_R_MINOR = 4;
    const RING_R_MAJOR = 7;       // every 5th dot
}
