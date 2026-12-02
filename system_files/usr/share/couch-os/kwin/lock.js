// CouchOS controller lock: keep the lock screen on top and focused (loaded by couch-os-padlock,
// unloaded when it unlocks). CAPTION is filled in by couch-os-padlock.
var CAPTION = "%CAPTION%";

function lockWindow() {
    var wins = workspace.windowList();
    for (var i = 0; i < wins.length; i++) {
        if ((wins[i].caption || "") === CAPTION) {
            return wins[i];
        }
    }
    return null;
}

function hold() {
    var w = lockWindow();
    if (!w) {
        return;
    }
    w.keepAbove = true;
    w.minimized = false;
    w.fullScreen = true;
    if (workspace.activeWindow !== w) {
        workspace.activeWindow = w;
    }
}

hold();
// Anything else that takes focus (Steam starting, a notification click) hands it straight back
workspace.windowActivated.connect(function (win) {
    var w = lockWindow();
    if (w && win !== w) {
        hold();
    }
});
workspace.windowAdded.connect(function () { hold(); });
