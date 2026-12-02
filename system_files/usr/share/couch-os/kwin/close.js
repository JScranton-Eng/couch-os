// CouchOS: politely close the window in front (like Alt+F4), run by
// couch-os-bpm close. Big Picture, the Control Center and the lock screen are never closed.
var PROTECTED = ["Steam Big Picture Mode", "CouchOS Control Center", "CouchOS Locked"];
var w = workspace.activeWindow;
if (w && w.normalWindow) {
    var caption = w.caption || "";
    var safe = true;
    for (var i = 0; i < PROTECTED.length; i++) {
        if (caption.indexOf(PROTECTED[i]) !== -1) {
            safe = false;
        }
    }
    if (safe) {
        w.closeWindow();
    }
}
