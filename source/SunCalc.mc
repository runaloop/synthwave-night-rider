import Toybox.Lang;
import Toybox.Math;

module SunCalc {

    const ZENITH = 90.833d;

    function sunsetMinutes(lat as Double, lon as Double, dayOfYear as Number,
                           utcOffsetHours as Double) as Number? {
        var lngHour = lon / 15.0;

        var t = dayOfYear + ((18.0 - lngHour) / 24.0);

        var m = (0.9856 * t) - 3.289;

        var l = m + (1.916 * sinDeg(m)) + (0.020 * sinDeg(2.0 * m)) + 282.634;
        l = norm360(l);

        var ra = atanDeg(0.91764 * tanDeg(l));
        ra = norm360(ra);
        var lQuad = Math.floor(l / 90.0) * 90.0;
        var raQuad = Math.floor(ra / 90.0) * 90.0;
        ra = ra + (lQuad - raQuad);
        ra = ra / 15.0;

        var sinDec = 0.39782 * sinDeg(l);
        var cosDec = cosDeg(asinDeg(sinDec));

        var cosH = (cosDeg(ZENITH) - (sinDec * sinDeg(lat)))
                   / (cosDec * cosDeg(lat));
        if (cosH > 1.0 || cosH < -1.0) {
            return null;
        }

        var h = acosDeg(cosH) / 15.0;

        var localMeanT = h + ra - (0.06571 * t) - 6.622;
        var ut = norm24(localMeanT - lngHour);
        var local = norm24(ut + utcOffsetHours);

        return (local * 60.0).toNumber();
    }

    function sinDeg(d as Double) as Double { return Math.sin(d * Math.PI / 180.0); }
    function cosDeg(d as Double) as Double { return Math.cos(d * Math.PI / 180.0); }
    function tanDeg(d as Double) as Double { return Math.tan(d * Math.PI / 180.0); }
    function asinDeg(x as Double) as Double { return Math.asin(x) * 180.0 / Math.PI; }
    function acosDeg(x as Double) as Double { return Math.acos(x) * 180.0 / Math.PI; }
    function atanDeg(x as Double) as Double { return Math.atan(x) * 180.0 / Math.PI; }

    function norm360(v as Double) as Double {
        var r = v;
        while (r < 0.0) { r += 360.0; }
        while (r >= 360.0) { r -= 360.0; }
        return r;
    }

    function norm24(v as Double) as Double {
        var r = v;
        while (r < 0.0) { r += 24.0; }
        while (r >= 24.0) { r -= 24.0; }
        return r;
    }
}
