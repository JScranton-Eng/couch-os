// CouchOS desktop setup. Plasma runs each update script once per user.
// To re-apply after changing it, save it under a new name (couch-os-desktop-v2.js).

var COUCHOS_LAUNCHERS = [
    "applications:couch-os-bigpicture.desktop",
    "applications:com.google.Chrome.desktop",
    "applications:com.moonlight_stream.Moonlight.desktop",
    "applications:net.retrodeck.retrodeck.desktop"
];
// Replaced by the pins above (Chrome is the default browser; Firefox is removed)
var DROP = [
    "preferred://browser",
    "applications:org.mozilla.firefox.desktop"
];
var WALLPAPER = "file:///usr/share/backgrounds/couchos/couchos.png";

function toList(value) {
    if (!value) return [];
    if (Array.isArray(value)) return value;
    return String(value).split(",");
}

// Taskbar pins: CouchOS apps first, then whatever was already pinned
var allPanels = panels();
for (var i = 0; i < allPanels.length; ++i) {
    var widgets = allPanels[i].widgets();
    for (var j = 0; j < widgets.length; ++j) {
        var w = widgets[j];
        if (w.type !== "org.kde.plasma.icontasks" && w.type !== "org.kde.plasma.taskmanager") continue;
        w.currentConfigGroup = ["General"];
        var existing = toList(w.readConfig("launchers", "")).filter(function (l) {
            l = String(l).trim();
            return l && DROP.indexOf(l) === -1 && COUCHOS_LAUNCHERS.indexOf(l) === -1;
        });
        w.writeConfig("launchers", COUCHOS_LAUNCHERS.concat(existing));
        w.reloadConfig();
    }
}

// Wallpaper on every desktop
var allDesktops = desktops();
for (var k = 0; k < allDesktops.length; ++k) {
    var d = allDesktops[k];
    d.wallpaperPlugin = "org.kde.image";
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d.writeConfig("Image", WALLPAPER);
}
