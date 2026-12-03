// CouchOS: hide / show Big Picture by its title (run by couch-os-bpm).
// MODE, CAPTION and CENTER are filled in by couch-os-bpm. MODE: toggle | show | hide
//   toggle with Big Picture in front  -> Control Center (Big Picture minimised)
//   toggle with a game or app in front -> Control Center over it
//   toggle with the Control Center in front -> back to the game/app if one is open,
//                                              otherwise Big Picture
var MODE = "%MODE%";
var CAPTION = "%CAPTION%";
var CENTER = "%CENTER%";
var LOCK = "CouchOS Locked";

function find(text) {
    var wins = workspace.windowList();
    for (var i = 0; i < wins.length; i++) {
        if ((wins[i].caption || "").indexOf(text) !== -1) {
            return wins[i];
        }
    }
    return null;
}

var bpm = find(CAPTION);
var center = find(CENTER);

function isApp(w) {      // a game or app window: not Big Picture, the Control Center or the lock
    if (!w || !w.normalWindow || w.desktopWindow || w.dock || w.skipTaskbar) {
        return false;
    }
    var c = w.caption || "";
    return w !== bpm && w !== center && c.indexOf(LOCK) === -1;
}

function raise(w) {
    w.minimized = false;
    workspace.activeWindow = w;
}

function openApp() {     // most recently used game/app window still open
    var order = workspace.stackingOrder;
    for (var i = order.length - 1; i >= 0; i--) {
        if (isApp(order[i]) && !order[i].minimized) {
            return order[i];
        }
    }
    return null;
}

var front = workspace.activeWindow;
if (MODE === "toggle") {
    if (isApp(front) && center) {
        raise(center);                              // in a game: Control Center over it
    } else if (bpm && front === bpm && !bpm.minimized) {
        bpm.minimized = true;                       // Big Picture -> Control Center behind it
        if (center) {
            raise(center);
        }
    } else {
        var app = openApp();
        if (app) {
            raise(app);                             // back to the game
        } else if (bpm) {
            raise(bpm);
        }
    }
} else if (bpm) {
    if (MODE === "hide") {
        bpm.minimized = true;
    } else {
        raise(bpm);
    }
}
