import Toybox.Graphics;
import Toybox.WatchUi;
import Toybox.System;
import Toybox.Lang;
import Toybox.Time;
import Toybox.Time.Gregorian;
import Toybox.ActivityMonitor;
import Toybox.Activity;
import Toybox.Math;
import Toybox.UserProfile;
import Toybox.Complications;
import Toybox.Weather;

class NightRiderView extends WatchUi.WatchFace {

    private var _fontLarge as WatchUi.FontResource?;
    private var _icFlame as WatchUi.BitmapResource?;
    private var _icHeart as WatchUi.BitmapResource?;
    private var _icFoot as WatchUi.BitmapResource?;
    private var _icSun as WatchUi.BitmapResource?;
    private var _icBatt as WatchUi.BitmapResource?;
    private var _icAlarm as WatchUi.BitmapResource?;
    private var _icWSun as WatchUi.BitmapResource?;
    private var _icCloudSun as WatchUi.BitmapResource?;
    private var _icCloud as WatchUi.BitmapResource?;
    private var _icRain as WatchUi.BitmapResource?;
    private var _icSnow as WatchUi.BitmapResource?;
    private var _lowPower as Boolean = false;
    private var _w as Number = 0;
    private var _h as Number = 0;

    function initialize() {
        WatchFace.initialize();
    }

    function onLayout(dc as Graphics.Dc) as Void {
        _fontLarge = WatchUi.loadResource(Rez.Fonts.DotLarge) as WatchUi.FontResource;
        _icFlame = WatchUi.loadResource(Rez.Drawables.IconFlame) as WatchUi.BitmapResource;
        _icHeart = WatchUi.loadResource(Rez.Drawables.IconHeart) as WatchUi.BitmapResource;
        _icFoot = WatchUi.loadResource(Rez.Drawables.IconFoot) as WatchUi.BitmapResource;
        _icSun = WatchUi.loadResource(Rez.Drawables.IconSun) as WatchUi.BitmapResource;
        _icBatt = WatchUi.loadResource(Rez.Drawables.IconBatt) as WatchUi.BitmapResource;
        _icAlarm = WatchUi.loadResource(Rez.Drawables.IconAlarm) as WatchUi.BitmapResource;
        _icWSun = WatchUi.loadResource(Rez.Drawables.IconWSun) as WatchUi.BitmapResource;
        _icCloudSun = WatchUi.loadResource(Rez.Drawables.IconCloudSun) as WatchUi.BitmapResource;
        _icCloud = WatchUi.loadResource(Rez.Drawables.IconCloud) as WatchUi.BitmapResource;
        _icRain = WatchUi.loadResource(Rez.Drawables.IconRain) as WatchUi.BitmapResource;
        _icSnow = WatchUi.loadResource(Rez.Drawables.IconSnow) as WatchUi.BitmapResource;
        _w = dc.getWidth();
        _h = dc.getHeight();
    }

    function onShow() as Void {
        if (Toybox has :Complications) {
            try {
                Complications.subscribeToUpdates(new Complications.Id(
                    Complications.COMPLICATION_TYPE_CALORIES));
                Complications.subscribeToUpdates(new Complications.Id(
                    Complications.COMPLICATION_TYPE_SUNSET));
            } catch (e) {
            }
        }
    }

    function onHide() as Void {
        if (Toybox has :Complications) {
            try {
                Complications.unsubscribeFromAllUpdates();
            } catch (e) {
            }
        }
    }

    function onEnterSleep() as Void {
        _lowPower = true;
        WatchUi.requestUpdate();
    }

    function onExitSleep() as Void {
        _lowPower = false;
        WatchUi.requestUpdate();
    }

    function onUpdate(dc as Graphics.Dc) as Void {
        var cx = _w / 2;
        var cy = _h / 2;

        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
        dc.clear();

        if (_lowPower) {
            return;
        }

        var clock = System.getClockTime();
        var timeStr = clock.hour.format("%02d") + ":" + clock.min.format("%02d");

        drawRing(dc, cx, cy);
        drawTopBlock(dc, cx);
        drawBottomBlock(dc, cx);
        drawGradientTime(dc, cx, cy, _fontLarge as WatchUi.FontResource, timeStr);
    }

    private function drawRing(dc as Graphics.Dc, cx as Number, cy as Number) as Void {
        var n = Style.RING_DOTS;
        var r = cx - Style.RING_INSET;
        for (var i = 0; i < n; i += 1) {
            var a = (i.toFloat() / n) * 2.0 * Math.PI - (Math.PI / 2.0);
            var ca = Math.cos(a);
            var sa = Math.sin(a);
            var major = (i % 5) == 0;
            dc.setColor(gradColor((sa + 1.0) / 2.0), Graphics.COLOR_TRANSPARENT);
            dc.fillCircle(cx + r * ca, cy + r * sa,
                major ? Style.RING_R_MAJOR : Style.RING_R_MINOR);
        }
    }

    private function drawGradientTime(dc as Graphics.Dc, cx as Number, cy as Number,
                                      font as WatchUi.FontResource, text as String) as Void {
        var fh = dc.getFontHeight(font);
        var top = cy - fh / 2;
        var strips = 24;
        var sh = fh.toFloat() / strips;
        for (var k = 0; k < strips; k += 1) {
            var t = k.toFloat() / (strips - 1);
            var yy = (top + k * sh).toNumber();
            dc.setClip(0, yy, _w, (sh + 1.5).toNumber());
            dc.setColor(gradColor(t), Graphics.COLOR_TRANSPARENT);
            dc.drawText(cx, cy, font, text,
                Graphics.TEXT_JUSTIFY_CENTER | Graphics.TEXT_JUSTIFY_VCENTER);
        }
        dc.clearClip();
    }

    private function drawTopBlock(dc as Graphics.Dc, cx as Number) as Void {
        var am = ActivityMonitor.getInfo();
        var steps = (am != null && am.steps != null) ? am.steps.format("%d") : "--";
        var hr = getHeartRate();
        var hrStr = (hr != null) ? hr.format("%d") : "--";
        if (Style.SIM_DEMO && (am == null || am.steps == null || am.steps == 0)) {
            steps = "8827";
        }
        if (Style.SIM_DEMO && hr == null) {
            hrStr = "70";
        }

        drawIconBox(dc, cx, (_h * Style.Y_TOP_BOX).toNumber(),
            _icFoot as WatchUi.BitmapResource, _icHeart as WatchUi.BitmapResource);

        var info = Gregorian.info(Time.now(), Time.FORMAT_MEDIUM);
        var wday = (info.day_of_week as String).substring(0, 3).toUpper();
        var yNum = (_h * Style.Y_TOP_ROW).toNumber();
        frostField(dc, cx - Style.CENTER_GAP, yNum, steps,
            Graphics.TEXT_JUSTIFY_RIGHT);
        field(dc, cx, yNum, Style.ACCENT, wday, Graphics.TEXT_JUSTIFY_CENTER);
        frostField(dc, cx + Style.CENTER_GAP, yNum, hrStr,
            Graphics.TEXT_JUSTIFY_LEFT);

        var yDate = (_h * Style.Y_DATE).toNumber();
        var dateStr = info.day.format("%02d") + " " + (info.month as String).toUpper();
        frostField(dc, cx, yDate, dateStr, Graphics.TEXT_JUSTIFY_CENTER);

        drawAlarmStatus(dc, yDate);
        drawWeatherStatus(dc, yDate);
    }

    private function drawAlarmStatus(dc as Graphics.Dc, yDate as Number) as Void {
        var alarms = System.getDeviceSettings().alarmCount;
        if (alarms == null || alarms <= 0) {
            if (!Style.SIM_DEMO) {
                return;
            }
            alarms = 1;
        }
        var ic = _icAlarm as WatchUi.BitmapResource;
        var ax = (_w * Style.X_ALARM).toNumber();
        var ay = yDate + Style.STATUS_DY;
        dc.drawBitmap(ax - ic.getWidth() / 2, ay - ic.getHeight() / 2, ic);
        dc.setColor(Style.ACCENT, Graphics.COLOR_TRANSPARENT);
        var n = alarms > 3 ? 3 : alarms;
        var bx = ax + ic.getWidth() / 2 + 7;
        for (var i = 0; i < n; i += 1) {
            dc.fillRoundedRectangle(bx + i * 11, ay - 8, 3, 16, 1);
        }
    }

    private function drawWeatherStatus(dc as Graphics.Dc, yDate as Number) as Void {
        var temp = null;
        var cond = null;
        if (Toybox has :Weather) {
            var cc = Weather.getCurrentConditions();
            if (cc != null) {
                temp = cc.temperature;
                cond = cc.condition;
            }
        }
        if (Style.SIM_DEMO && temp == null) {
            temp = 18;
        }
        if (temp == null) {
            return;
        }
        if (System.getDeviceSettings().temperatureUnits == System.UNIT_STATUTE) {
            temp = temp * 9 / 5 + 32;
        }
        var ic = weatherIcon(cond);
        var ax = (_w * Style.X_WEATHER).toNumber();
        var ay = yDate + Style.STATUS_DY;
        dc.drawBitmap(ax - ic.getWidth() / 2, ay - ic.getHeight() / 2, ic);
        frostField(dc, ax - ic.getWidth() / 2 - 7, yDate,
            temp.format("%d") + "°", Graphics.TEXT_JUSTIFY_RIGHT);
    }

    private function weatherIcon(cond as Weather.Condition?) as WatchUi.BitmapResource {
        if (cond == null) {
            return _icCloudSun as WatchUi.BitmapResource;
        }
        if (cond == Weather.CONDITION_CLEAR || cond == Weather.CONDITION_MOSTLY_CLEAR
            || cond == Weather.CONDITION_FAIR) {
            return _icWSun as WatchUi.BitmapResource;
        }
        if (cond == Weather.CONDITION_PARTLY_CLOUDY || cond == Weather.CONDITION_PARTLY_CLEAR
            || cond == Weather.CONDITION_THIN_CLOUDS) {
            return _icCloudSun as WatchUi.BitmapResource;
        }
        if (cond == Weather.CONDITION_SNOW || cond == Weather.CONDITION_LIGHT_SNOW
            || cond == Weather.CONDITION_HEAVY_SNOW || cond == Weather.CONDITION_WINTRY_MIX
            || cond == Weather.CONDITION_RAIN_SNOW || cond == Weather.CONDITION_LIGHT_RAIN_SNOW
            || cond == Weather.CONDITION_HEAVY_RAIN_SNOW || cond == Weather.CONDITION_FLURRIES
            || cond == Weather.CONDITION_SLEET || cond == Weather.CONDITION_ICE
            || cond == Weather.CONDITION_ICE_SNOW || cond == Weather.CONDITION_HAIL
            || cond == Weather.CONDITION_FREEZING_RAIN
            || cond == Weather.CONDITION_CHANCE_OF_SNOW) {
            return _icSnow as WatchUi.BitmapResource;
        }
        if (cond == Weather.CONDITION_RAIN || cond == Weather.CONDITION_LIGHT_RAIN
            || cond == Weather.CONDITION_HEAVY_RAIN || cond == Weather.CONDITION_DRIZZLE
            || cond == Weather.CONDITION_SHOWERS || cond == Weather.CONDITION_LIGHT_SHOWERS
            || cond == Weather.CONDITION_HEAVY_SHOWERS
            || cond == Weather.CONDITION_SCATTERED_SHOWERS
            || cond == Weather.CONDITION_CHANCE_OF_SHOWERS
            || cond == Weather.CONDITION_THUNDERSTORMS
            || cond == Weather.CONDITION_SCATTERED_THUNDERSTORMS
            || cond == Weather.CONDITION_CHANCE_OF_THUNDERSTORMS
            || cond == Weather.CONDITION_UNKNOWN_PRECIPITATION) {
            return _icRain as WatchUi.BitmapResource;
        }
        return _icCloud as WatchUi.BitmapResource;
    }

    private function drawBottomBlock(dc as Graphics.Dc, cx as Number) as Void {
        var cal = getActiveCalories();
        var batt = System.getSystemStats().battery.format("%d") + "%";
        var sunset = getSunsetStr();
        if (Style.SIM_DEMO && (cal.equals("--") || cal.equals("0"))) {
            cal = "61";
        }
        if (Style.SIM_DEMO && sunset.equals("--:--")) {
            sunset = "21:28";
        }

        frostField(dc, cx, (_h * Style.Y_CAL).toNumber(), cal,
            Graphics.TEXT_JUSTIFY_CENTER);

        var yNum = (_h * Style.Y_BOT_ROW).toNumber();
        frostField(dc, cx - Style.CENTER_GAP, yNum, batt,
            Graphics.TEXT_JUSTIFY_RIGHT);
        var flame = _icFlame as WatchUi.BitmapResource;
        dc.drawBitmap(cx - flame.getWidth() / 2, yNum - flame.getHeight() / 2, flame);
        frostField(dc, cx + Style.CENTER_GAP, yNum, sunset,
            Graphics.TEXT_JUSTIFY_LEFT);

        drawIconBox(dc, cx, (_h * Style.Y_BOT_BOX).toNumber(),
            _icBatt as WatchUi.BitmapResource, _icSun as WatchUi.BitmapResource);
    }

    private function drawIconBox(dc as Graphics.Dc, cx as Number, cy as Number,
                                 left as WatchUi.BitmapResource,
                                 right as WatchUi.BitmapResource) as Void {
        gradientRoundRect(dc, cx - Style.BOX_W / 2, cy - Style.BOX_H / 2,
            Style.BOX_W, Style.BOX_H);
        var iw = left.getWidth();
        var ih = left.getHeight();
        dc.drawBitmap(cx - Style.ICON_GAP / 2 - iw, cy - ih / 2, left);
        dc.drawBitmap(cx + Style.ICON_GAP / 2, cy - right.getHeight() / 2, right);
    }

    private function gradientRoundRect(dc as Graphics.Dc, x as Number, y as Number,
                                       w as Number, h as Number) as Void {
        var strips = 24;
        var sw = w.toFloat() / strips;
        for (var k = 0; k < strips; k += 1) {
            var t = k.toFloat() / (strips - 1);
            var sx = (x + k * sw).toNumber();
            dc.setClip(sx, y, (sw + 2.0).toNumber(), h);
            dc.setColor(gradColor(t), Graphics.COLOR_TRANSPARENT);
            dc.fillRoundedRectangle(x, y, w, h, Style.BOX_RAD);
        }
        dc.clearClip();
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        dc.fillRoundedRectangle(x + Style.BOX_PEN, y + Style.BOX_PEN,
            w - 2 * Style.BOX_PEN, h - 2 * Style.BOX_PEN,
            Style.BOX_RAD - Style.BOX_PEN);
    }

    private function field(dc as Graphics.Dc, x as Number, y as Number,
                           color as Number, text as String, justify as Number) as Void {
        dc.setColor(color, Graphics.COLOR_TRANSPARENT);
        dc.drawText(x, y, Style.FIELD_FONT, text,
            justify | Graphics.TEXT_JUSTIFY_VCENTER);
    }

    private function frostField(dc as Graphics.Dc, x as Number, y as Number,
                                text as String, justify as Number) as Void {
        var fh = dc.getFontHeight(Style.FIELD_FONT);
        var top = y - fh / 2;
        var base = top + Graphics.getFontAscent(Style.FIELD_FONT);
        var inkH = Graphics.getFontAscent(Style.FIELD_FONT) * 0.84;
        var strips = 10;
        var sh = fh.toFloat() / strips;
        for (var k = 0; k < strips; k += 1) {
            var yy = top + k * sh;
            var t = ((yy + sh / 2.0) - (base - inkH)) / inkH;
            if (t < 0) { t = 0.0; }
            if (t > 1) { t = 1.0; }
            dc.setClip(0, yy.toNumber(), _w, (sh + 1.5).toNumber());
            dc.setColor(frostColor(t), Graphics.COLOR_TRANSPARENT);
            dc.drawText(x, y, Style.FIELD_FONT, text,
                justify | Graphics.TEXT_JUSTIFY_VCENTER);
        }
        dc.clearClip();
    }

    private function lerpColor(c0 as Number, c1 as Number, t as Float) as Number {
        var r0 = (c0 >> 16) & 0xFF;
        var g0 = (c0 >> 8) & 0xFF;
        var b0 = c0 & 0xFF;
        var r = (r0 + (((c1 >> 16) & 0xFF) - r0) * t).toNumber();
        var g = (g0 + (((c1 >> 8) & 0xFF) - g0) * t).toNumber();
        var b = (b0 + ((c1 & 0xFF) - b0) * t).toNumber();
        return (r << 16) | (g << 8) | b;
    }

    private function gradColor(t as Float) as Number {
        return lerpColor(Style.GRAD_TOP, Style.GRAD_BOT, t);
    }

    private function frostColor(t as Float) as Number {
        return lerpColor(Style.FROST_TOP, Style.FROST_BOT, t);
    }

    private function getActiveCalories() as String {
        var am = ActivityMonitor.getInfo();
        if (am == null || am.calories == null) {
            return "--";
        }
        var total = am.calories as Number;
        var comp = readComplicationNumber(Complications.COMPLICATION_TYPE_CALORIES);
        if (comp != null && comp < total) {
            return comp.format("%d");
        }
        var prof = UserProfile.getProfile();
        if (prof == null || prof.weight == null || prof.height == null
            || prof.birthYear == null || (prof.weight as Number) == 0
            || (prof.height as Number) == 0) {
            return total.format("%d");
        }
        var kg = (prof.weight as Number).toFloat() / 1000.0;
        var year = Gregorian.info(Time.now(), Time.FORMAT_SHORT).year as Number;
        var age = year - (prof.birthYear as Number);
        var restDaily = 12.2 * kg + 7.628 * (prof.height as Number)
            - 6.116 * age
            + ((prof.gender == UserProfile.GENDER_FEMALE) ? -197.6 : 5.2);
        var clk = System.getClockTime();
        var frac = (clk.hour * 60 + clk.min).toFloat() / 1440.0;
        var active = total - (restDaily * frac).toNumber();
        if (active < 0) {
            active = 0;
        }
        return active.format("%d");
    }

    private function readComplicationNumber(type as Complications.Type) as Number? {
        if (!(Toybox has :Complications)) {
            return null;
        }
        try {
            var c = Complications.getComplication(new Complications.Id(type));
            if (c != null && c.value != null && c.value instanceof Number) {
                return c.value as Number;
            }
        } catch (e) {
        }
        return null;
    }

    private function getHeartRate() as Number? {
        var info = Activity.getActivityInfo();
        if (info != null && info.currentHeartRate != null) {
            return info.currentHeartRate;
        }
        var hist = ActivityMonitor.getHeartRateHistory(1, true);
        if (hist != null) {
            var s = hist.next();
            if (s != null && s.heartRate != ActivityMonitor.INVALID_HR_SAMPLE) {
                return s.heartRate;
            }
        }
        return null;
    }

    private function getSunsetStr() as String {
        var sec = readComplicationNumber(Complications.COMPLICATION_TYPE_SUNSET);
        if (sec != null) {
            return (sec / 3600).format("%02d") + ":"
                + ((sec % 3600) / 60).format("%02d");
        }
        var info = Activity.getActivityInfo();
        if (info == null || info.currentLocation == null) {
            return "--:--";
        }
        var deg = info.currentLocation.toDegrees();
        var lat = deg[0];
        var lon = deg[1];

        var g = Gregorian.info(Time.now(), Time.FORMAT_SHORT);
        var doy = dayOfYear(g.year, g.month, g.day);
        var offH = System.getClockTime().timeZoneOffset.toDouble() / 3600.0;

        var mins = SunCalc.sunsetMinutes(lat, lon, doy, offH);
        if (mins == null) {
            return "--:--";
        }
        var hh = (mins / 60).toNumber();
        var mm = (mins % 60).toNumber();
        return hh.format("%02d") + ":" + mm.format("%02d");
    }

    private function dayOfYear(year as Number, month as Number, day as Number) as Number {
        var cum = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334];
        var d = cum[month - 1] + day;
        var leap = (year % 4 == 0 && year % 100 != 0) || (year % 400 == 0);
        if (leap && month > 2) { d += 1; }
        return d;
    }
}
