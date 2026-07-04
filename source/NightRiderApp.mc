import Toybox.Application;
import Toybox.WatchUi;
import Toybox.Lang;

class NightRiderApp extends Application.AppBase {

    function initialize() {
        AppBase.initialize();
    }

    function getInitialView() as [WatchUi.Views] or [WatchUi.Views, WatchUi.InputDelegates] {
        return [ new NightRiderView(), new NightRiderDelegate() ];
    }
}
