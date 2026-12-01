// CouchOS rev 14: pin the Control Center next to Big Picture on the taskbar.
// Plasma runs each update script once per user.
var CENTER = "applications:couch-os-center.desktop";
var AFTER = "applications:couch-os-bigpicture.desktop";

function toList(value) {
    if (!value) return [];
    if (Array.isArray(value)) return value;
    return String(value).split(",");
}

var allPanels = panels();
for (var i = 0; i < allPanels.length; ++i) {
    var widgets = allPanels[i].widgets();
    for (var j = 0; j < widgets.length; ++j) {
        var w = widgets[j];
        if (w.type !== "org.kde.plasma.icontasks" && w.type !== "org.kde.plasma.taskmanager") continue;
        w.currentConfigGroup = ["General"];
        var list = toList(w.readConfig("launchers", "")).filter(function (l) {
            l = String(l).trim();
            return l && l !== CENTER;
        });
        var at = list.indexOf(AFTER);
        list.splice(at >= 0 ? at + 1 : 0, 0, CENTER);
        w.writeConfig("launchers", list);
        w.reloadConfig();
    }
}
