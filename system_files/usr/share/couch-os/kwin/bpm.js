// CouchOS: hide / show the Steam Big Picture window (run by couch-os-bpm).
// MODE is filled in by couch-os-bpm: toggle | show | hide
var MODE = "%MODE%";
var bpm = null;
var wins = workspace.windowList();
for (var i = 0; i < wins.length; i++) {
    var caption = wins[i].caption || "";
    if (caption.indexOf("Steam Big Picture Mode") !== -1) {
        bpm = wins[i];
        break;
    }
}
if (bpm) {
    var showing = (workspace.activeWindow === bpm) && !bpm.minimized;
    if (MODE === "hide" || (MODE === "toggle" && showing)) {
        bpm.minimized = true;
    } else {
        bpm.minimized = false;
        workspace.activeWindow = bpm;
    }
}
