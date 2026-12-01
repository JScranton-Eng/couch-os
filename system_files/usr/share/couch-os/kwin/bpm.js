// CouchOS: hide / show a window by its title (run by couch-os-bpm).
// MODE and CAPTION are filled in by couch-os-bpm. MODE: toggle | show | hide
var MODE = "%MODE%";
var CAPTION = "%CAPTION%";
var bpm = null;
var wins = workspace.windowList();
for (var i = 0; i < wins.length; i++) {
    var caption = wins[i].caption || "";
    if (caption.indexOf(CAPTION) !== -1) {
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
