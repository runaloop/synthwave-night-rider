import Toybox.WatchUi;
import Toybox.Lang;
import Toybox.System;
import Toybox.Complications;

class NightRiderDelegate extends WatchUi.WatchFaceDelegate {

    function initialize() {
        WatchFaceDelegate.initialize();
    }

    function onPress(clickEvent as WatchUi.ClickEvent) as Boolean {
        if (!(Toybox has :Complications)) {
            return false;
        }
        var xy = clickEvent.getCoordinates();
        var x = xy[0];
        var y = xy[1];
        var s = System.getDeviceSettings();
        var w = s.screenWidth;
        var h = s.screenHeight;

        if (y >= h * 0.17 && y <= h * 0.29) {
            if (x <= w * 0.40) {
                return openComplication(Complications.COMPLICATION_TYPE_STEPS);
            }
            if (x >= w * 0.60) {
                return openComplication(Complications.COMPLICATION_TYPE_HEART_RATE);
            }
        }
        if (y > h * 0.29 && y <= h * 0.385) {
            if (x >= w / 2 - 80 && x <= w / 2 + 80) {
                return openComplication(Complications.COMPLICATION_TYPE_CALENDAR_EVENTS);
            }
            if (x >= w * 0.66) {
                return openComplication(Complications.COMPLICATION_TYPE_CURRENT_WEATHER);
            }
        }
        if (y >= h * 0.61 && y <= h * 0.73
            && x >= w / 2 - 70 && x <= w / 2 + 70) {
            return openComplication(Complications.COMPLICATION_TYPE_CALORIES);
        }
        if (y > h * 0.73 && y <= h * 0.83) {
            if (x <= w * 0.40) {
                return openComplication(Complications.COMPLICATION_TYPE_BATTERY);
            }
            if (x >= w * 0.60) {
                return openComplication(Complications.COMPLICATION_TYPE_SUNSET);
            }
        }
        return false;
    }

    private function openComplication(type as Complications.Type) as Boolean {
        try {
            Complications.exitTo(new Complications.Id(type));
            return true;
        } catch (e) {
            return false;
        }
    }
}
