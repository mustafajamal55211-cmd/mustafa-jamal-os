#!/usr/bin/env python3
import json, os, re, shutil
import random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

cfg = json.load(open("theme/config.json", encoding="utf-8"))
def clean_txt(v, fb):
    return re.sub(r"[^a-zA-Z0-9 _.-]", "", str(v or "")).strip() or fb

SYS_NAME = clean_txt(cfg.get("system_name"), "CustomOS")
TAGLINE = clean_txt(cfg.get("tagline"), "Erstellt mit Mustafa Factory")
HOST = re.sub(r"[^a-z0-9-]", "", cfg.get("hostname", "custom-pc").lower()) or "custom-pc"
USER = re.sub(r"[^a-z0-9_-]", "", cfg.get("username", "mustafa").lower()) or "mustafa"
if USER == "root": USER = "mustafa"
PASS = re.sub(r"[\s'\"\\$`|;&]", "", cfg.get("password", "1234")) or "1234"
DESKTOP = cfg.get("desktop", "XFCE")
COLS = cfg.get("colors", {})

def hex_rgb(hx, fb):
    hx = str(hx or "").lstrip("#")
    if len(hx) == 6:
        try: return tuple(int(hx[i:i+2], 16) for i in (0, 2, 4))
        except Exception: pass
    return fb

BG1 = hex_rgb(COLS.get("bg_top"), (10, 18, 48))
BG2 = hex_rgb(COLS.get("bg_bottom"), (52, 16, 88))
ACC = hex_rgb(COLS.get("accent"), (56, 189, 248))
P_BG = COLS.get("panel_bg", "rgba(18, 12, 48, 0.88)")
ACC_HEX = "#" + "".join(f"{x:02x}" for x in ACC)

CHROOT = "config/includes.chroot"
for d in [
    f"{CHROOT}/usr/share/customos", f"{CHROOT}/usr/local/bin", f"{CHROOT}/usr/share/applications",
    f"{CHROOT}/etc/lightdm", f"{CHROOT}/etc/default", f"{CHROOT}/etc/sysctl.d", f"{CHROOT}/etc/sudoers.d",
    f"{CHROOT}/etc/systemd/system/multi-user.target.wants", f"{CHROOT}/etc/skel/Bilder", f"{CHROOT}/etc/skel/Schreibtisch",
    f"{CHROOT}/etc/skel/.config/gtk-3.0", f"{CHROOT}/etc/skel/.config/autostart",
    f"{CHROOT}/etc/skel/.config/xfce4/panel", f"{CHROOT}/etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml",
    f"{CHROOT}/etc/xdg/xfce4/panel", f"{CHROOT}/etc/xdg/xfce4/xfconf/xfce-perchannel-xml",
    "config/hooks/live", "config/includes.binary/isolinux", "config/includes.binary/boot/grub", "config/package-lists"
]:
    os.makedirs(d, exist_ok=True)

json.dump({"system_name": SYS_NAME, "colors": {"accent": ACC_HEX}}, open(f"{CHROOT}/usr/share/customos/config.json", "w"))

DMAP = {
    "XFCE": ["lightdm", "lightdm-gtk-greeter", "xfce4", "xfce4-goodies"],
    "KDE": ["sddm", "kde-plasma-desktop", "plasma-workspace", "kwin-wayland", "konsole", "dolphin"],
    "GNOME": ["gdm3", "gnome-core", "gnome-terminal", "nautilus"],
    "Cinnamon": ["lightdm", "lightdm-gtk-greeter", "cinnamon-core"],
    "MATE": ["lightdm", "lightdm-gtk-greeter", "mate-desktop-environment-core"],
    "LXQt": ["lightdm", "lightdm-gtk-greeter", "lxqt-core", "qterminal"],
    "LXDE": ["lightdm", "lightdm-gtk-greeter", "lxde-core", "lxterminal"],
}
open("theme/desktop_packages.txt", "w").write("\n".join(DMAP.get(DESKTOP, DMAP["XFCE"])) + "\n")

def mk_logo(sz, out_p):
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((2, 2, sz-3, sz-3), fill=BG1+(255,), outline=ACC+(255,), width=max(2, sz//16))
    d.ellipse((6, 6, sz-7, sz-7), outline=(250, 204, 21, 220), width=max(1, sz//28))
    try: fnt = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(sz * 0.48))
    except Exception: fnt = ImageFont.load_default()
    ch = SYS_NAME[0].upper(); bb = d.textbbox((0, 0), ch, font=fnt)
    d.text(((sz-(bb[2]-bb[0]))//2 - bb[0], (sz-(bb[3]-bb[1]))//2 - bb[1]), ch, font=fnt, fill=(255,255,255,255))
    im.save(out_p, "PNG")

mk_logo(64, f"{CHROOT}/usr/share/customos/logo-64.png")
mk_logo(256, f"{CHROOT}/usr/share/customos/logo-256.png")
l256 = Image.open(f"{CHROOT}/usr/share/customos/logo-256.png").convert("RGBA")

W, H = 1920, 1080
wp = Image.new("RGBA", (W, H)); wd = ImageDraw.Draw(wp)
for y in range(H):
    t = y / float(H)
    wd.line([(0, y), (W, y)], fill=tuple(int(BG1[i]*(1-t)+BG2[i]*t) for i in range(3))+(255,))
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse((W//2-320, int(H*0.30)-320, W//2+320, int(H*0.30)+320), fill=ACC+(135,))
gd.ellipse((W//2-180, int(H*0.30)-180, W//2+180, int(H*0.30)+180), fill=(255, 255, 255, 85))
glow = glow.filter(ImageFilter.GaussianBlur(110))
wp = Image.alpha_composite(wp, glow)
wd = ImageDraw.Draw(wp)
rng = random.Random(7)
for _ in range(95):
    sx, sy, sr = rng.randint(0, W), rng.randint(0, H), rng.randint(1, 3)
    wd.ellipse((sx-sr, sy-sr, sx+sr, sy+sr), fill=(255, 255, 255, rng.randint(80, 210)))
wp.paste(l256, (W//2 - 128, int(H*0.18)), l256)
try:
    fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64)
    fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28)
except Exception: fb = fs = ImageFont.load_default()
b1 = wd.textbbox((0,0), SYS_NAME, font=fb); wd.text(((W-(b1[2]-b1[0]))//2, int(H*0.45)), SYS_NAME, font=fb, fill=(255,255,255,245))
b2 = wd.textbbox((0,0), TAGLINE, font=fs); wd.text(((W-(b2[2]-b2[0]))//2, int(H*0.53)), TAGLINE, font=fs, fill=ACC+(240,))
wp.convert("RGB").save(f"{CHROOT}/usr/share/customos/wallpaper.png", "PNG")
shutil.copy(f"{CHROOT}/usr/share/customos/wallpaper.png", f"{CHROOT}/etc/skel/Bilder/{SYS_NAME}-Hintergrund.png")

def mk_boot(bw, bh, op):
    ImageOps.fit(wp.convert("RGBA"), (bw, bh), method=Image.Resampling.LANCZOS).convert("RGB").save(op, "PNG")
mk_boot(640, 480, "config/includes.binary/isolinux/splash.png"); mk_boot(800, 600, "config/includes.binary/boot/grub/splash.png")
if os.path.isdir("/usr/share/live/build/bootloaders"):
    if os.path.exists("config/bootloaders"): shutil.rmtree("config/bootloaders")
    shutil.copytree("/usr/share/live/build/bootloaders", "config/bootloaders", symlinks=True, ignore_dangling_symlinks=True)
    for sub, sz in [("isolinux", (640, 480)), ("syslinux_common", (640, 480)), ("grub-pc", (800, 600)), ("grub-efi", (800, 600))]:
        p = f"config/bootloaders/{sub}"
        if os.path.isdir(p):
            sp = os.path.join(p, "splash.png")
            if os.path.exists(os.path.join(p, "splash.svg")): os.remove(os.path.join(p, "splash.svg"))
            if os.path.islink(sp): os.unlink(sp)
            mk_boot(sz[0], sz[1], sp)
    tt = "config/bootloaders/grub-pc/live-theme/theme.txt"
    if os.path.exists(tt): txt = open(tt).read(); open(tt, "w").write(txt.replace("Live Boot Menu with GRUB", SYS_NAME))
    mc = "config/bootloaders/syslinux_common/menu.cfg"
    if os.path.exists(mc): txt = open(mc).read(); open(mc, "w").write(txt.replace("menu title Boot menu", f"menu title {SYS_NAME}"))

for fn in ["custom-widgets.py", "custom-waydroid.py"]:
    shutil.copy(f"theme/{fn}", f"{CHROOT}/usr/local/bin/{fn}"); os.chmod(f"{CHROOT}/usr/local/bin/{fn}", 0o755)

desk_list = [
    ("01-Firefox.desktop", "Firefox", "firefox-esr", "firefox-esr"),
    ("02-Waydroid.desktop", "Google Play Store", "phone", "python3 /usr/local/bin/custom-waydroid.py"),
    ("03-Explorer.desktop", "Dateien", "system-file-manager", "thunar || dolphin || nautilus"),
    ("04-Terminal.desktop", "Terminal", "utilities-terminal", "xfce4-terminal || konsole || gnome-terminal"),
]
for idx, app in enumerate(cfg.get("custom_apps", [])):
    fn = re.sub(r"[^a-zA-Z0-9_.-]", "", app.get("filename", f"app_{idx}.py"))
    if not fn.endswith(".py"): fn += ".py"
    open(f"{CHROOT}/usr/local/bin/{fn}", "w", encoding="utf-8").write(app.get("code", ""))
    os.chmod(f"{CHROOT}/usr/local/bin/{fn}", 0o755)
    desk_list.append((f"1{idx}-{fn}.desktop", clean_txt(app.get("name"), f"App {idx+1}"), clean_txt(app.get("icon"), "applications-utilities"), f"python3 /usr/local/bin/{fn}"))

for fn, nm, ic, ex in desk_list:
    c = f"[Desktop Entry]\nVersion=1.0\nType=Application\nName={nm}\nIcon={ic}\nExec={ex}\nTerminal=false\n"
    open(f"{CHROOT}/etc/skel/Schreibtisch/{fn}", "w").write(c); os.chmod(f"{CHROOT}/etc/skel/Schreibtisch/{fn}", 0o755)
    open(f"{CHROOT}/usr/share/applications/{fn}", "w").write(c)

open(f"{CHROOT}/etc/skel/.config/gtk-3.0/gtk.css", "w").write(f".xfce4-panel, .xfce4-panel .background, .xfce4-panel.background {{ background-color: {P_BG}; background-image: none; border: 1.5px solid {ACC_HEX}; border-radius: 14px; color: #f8fafc; }}\n.xfce4-panel.background button, .xfce4-panel.background frame, .xfce4-panel.background box, .xfce4-panel.background widget {{ background-color: transparent; background-image: none; border: none; box-shadow: none; outline: none; color: #f8fafc; }}\n")
open(f"{CHROOT}/etc/skel/.config/xfce4/panel/whiskermenu-1.rc", "w").write(f"button-icon=/usr/share/customos/logo-64.png\nbutton-title= {SYS_NAME}\nshow-button-title=true\nshow-button-icon=true\n")

for pid, fn in [(1,"01-Firefox.desktop"), (2,"02-Waydroid.desktop"), (3,"03-Explorer.desktop")]:
    ld = f"{CHROOT}/etc/skel/.config/xfce4/panel/launcher-{pid+1}"; os.makedirs(ld, exist_ok=True)
    shutil.copy(f"{CHROOT}/usr/share/applications/{fn}", f"{ld}/{fn}")

pxml = f"""<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfce4-panel" version="1.0"><property name="configver" type="int" value="2"/>
  <property name="panels" type="array"><value type="int" value="1"/><property name="dark-mode" type="bool" value="true"/>
    <property name="panel-1" type="empty"><property name="position" type="string" value="p=10;x=0;y=0"/><property name="length" type="uint" value="96"/><property name="position-locked" type="bool" value="true"/><property name="icon-size" type="uint" value="26"/><property name="size" type="uint" value="48"/><property name="background-style" type="uint" value="0"/>
      <property name="plugin-ids" type="array"><value type="int" value="1"/><value type="int" value="2"/><value type="int" value="3"/><value type="int" value="4"/><value type="int" value="5"/><value type="int" value="6"/><value type="int" value="7"/><value type="int" value="8"/><value type="int" value="9"/></property>
    </property>
  </property>
  <property name="plugins" type="empty">
    <property name="plugin-1" type="string" value="whiskermenu"/>
    <property name="plugin-2" type="string" value="launcher"><property name="items" type="array"><value type="string" value="01-Firefox.desktop"/></property></property>
    <property name="plugin-3" type="string" value="launcher"><property name="items" type="array"><value type="string" value="02-Waydroid.desktop"/></property></property>
    <property name="plugin-4" type="string" value="launcher"><property name="items" type="array"><value type="string" value="03-Explorer.desktop"/></property></property>
    <property name="plugin-5" type="string" value="tasklist"><property name="grouping" type="uint" value="1"/><property name="show-labels" type="bool" value="false"/><property name="flat-buttons" type="bool" value="true"/></property>
    <property name="plugin-6" type="string" value="separator"><property name="expand" type="bool" value="true"/><property name="style" type="uint" value="0"/></property>
    <property name="plugin-7" type="string" value="systray"><property name="square-icons" type="bool" value="true"/></property>
    <property name="plugin-8" type="string" value="pulseaudio"/><property name="plugin-9" type="string" value="clock"><property name="mode" type="uint" value="2"/><property name="digital-layout" type="uint" value="1"/><property name="digital-time-format" type="string" value="%H:%M"/><property name="digital-date-format" type="string" value="%d.%m.%Y"/></property>
  </property>
</channel>"""
open(f"{CHROOT}/etc/xdg/xfce4/panel/default.xml", "w").write(pxml)
open(f"{CHROOT}/etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml", "w").write(pxml)
open(f"{CHROOT}/etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?><channel name="xfce4-desktop" version="1.0"><property name="desktop-icons" type="empty"><property name="style" type="int" value="2"/><property name="file-icons" type="empty"><property name="show-home" type="bool" value="false"/><property name="show-filesystem" type="bool" value="false"/><property name="show-trash" type="bool" value="true"/><property name="show-removable" type="bool" value="true"/></property></property></channel>\n')
open(f"{CHROOT}/etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?><channel name="xsettings" version="1.0"><property name="Net" type="empty"><property name="ThemeName" type="string" value="Arc-Dark"/><property name="IconThemeName" type="string" value="Papirus-Dark"/></property></channel>\n')

init_sh = """#!/bin/bash
xdg-user-dirs-update 2>/dev/null || true
BDIR=$(xdg-user-dir PICTURES 2>/dev/null || echo "$HOME/Bilder")
DDIR=$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Schreibtisch")
mkdir -p "$BDIR" "$DDIR"
cp -n /etc/skel/Bilder/* "$BDIR/" 2>/dev/null || true
cp -n /etc/skel/Schreibtisch/*.desktop "$DDIR/" 2>/dev/null || true
chmod +x "$DDIR"/*.desktop 2>/dev/null || true
for f in "$DDIR"/*.desktop; do gio set "$f" metadata::trusted true 2>/dev/null || true; done
if [ ! -f "$HOME/.config/.custom-wp-done" ]; then
  sleep 2
  for m in $(xrandr --query 2>/dev/null | awk '/ connected/{print $1}') Virtual-1 eDP-1 HDMI-1 VGA-1 DP-1; do
    xfconf-query -c xfce4-desktop -p "/backdrop/screen0/monitor${m}/workspace0/last-image" -n -t string -s /usr/share/customos/wallpaper.png 2>/dev/null || true
  done
  xfdesktop --reload 2>/dev/null || true
  mkdir -p "$HOME/.config" && touch "$HOME/.config/.custom-wp-done"
fi
"""
open(f"{CHROOT}/usr/local/bin/custom-init", "w").write(init_sh); os.chmod(f"{CHROOT}/usr/local/bin/custom-init", 0o755)
open(f"{CHROOT}/etc/skel/.config/autostart/custom-init.desktop", "w").write("[Desktop Entry]\nType=Application\nName=Init\nExec=/usr/local/bin/custom-init\nX-GNOME-Autostart-enabled=true\n")
open(f"{CHROOT}/etc/skel/.config/autostart/custom-widgets.desktop", "w").write("[Desktop Entry]\nType=Application\nName=Widgets\nExec=bash -c 'sleep 2 && python3 /usr/local/bin/custom-widgets.py'\nX-GNOME-Autostart-enabled=true\n")
open(f"{CHROOT}/etc/lightdm/lightdm-gtk-greeter.conf", "w").write("[greeter]\nbackground=/usr/share/customos/wallpaper.png\ndefault-user-image=/usr/share/customos/logo-256.png\ntheme-name=Arc-Dark\nicon-theme-name=Papirus-Dark\n")
open(f"{CHROOT}/etc/default/zramswap", "w").write("ALGO=lz4\nPERCENT=50\nPRIORITY=100\n")
open(f"{CHROOT}/etc/sudoers.d/custom-os", "w").write(f"%sudo ALL=(ALL) NOPASSWD: /usr/bin/waydroid, /usr/bin/systemctl\n{USER} ALL=(ALL) NOPASSWD: /usr/bin/waydroid, /usr/bin/systemctl\n")
os.chmod(f"{CHROOT}/etc/sudoers.d/custom-os", 0o440)
open(f"{CHROOT}/etc/systemd/system/custom-user-pass.service", "w").write(f"[Unit]\nDescription=Custom User Password\nAfter=live-config.service\nBefore=lightdm.service\n\n[Service]\nType=oneshot\nExecStart=/bin/bash -c 'id {USER} && echo \"{USER}:{PASS}\" | chpasswd && usermod -aG sudo,netdev,bluetooth,video,audio {USER} || true'\nRemainAfterExit=yes\n\n[Install]\nWantedBy=multi-user.target\n")

wd_pre = """python3 - << 'PYDL' || true
import json, os, sys, urllib.request, zipfile
sys.path.insert(0, "/usr/lib/waydroid")
try:
    import tools.config
    s_ota = tools.config.defaults.get("system_ota", "https://ota.waydro.id/system") + "/lineage/waydroid_x86_64/GAPPS.json"
    v_ota = tools.config.defaults.get("vendor_ota", "https://ota.waydro.id/vendor") + "/lineage/waydroid_x86_64/MAINLINE.json"
    os.makedirs("/usr/share/waydroid-extra/images", exist_ok=True)
    for url, zname in [(s_ota, "/tmp/sys.zip"), (v_ota, "/tmp/ven.zip")]:
        dl = json.loads(urllib.request.urlopen(url, timeout=25).read().decode())["response"][0]["url"]
        urllib.request.urlretrieve(dl, zname)
        with zipfile.ZipFile(zname) as zf: zf.extractall("/usr/share/waydroid-extra/images")
        os.remove(zname)
    print("Waydroid GAPPS offline vorinstalliert!")
except Exception as e:
    print("Waydroid Offline-Skip:", e)
PYDL"""

open("config/hooks/live/010-custom.hook.chroot", "w").write(f"""#!/bin/bash
set -e
mkdir -p /etc/alternatives /usr/share/images/desktop-base /etc/systemd/system/multi-user.target.wants /usr/share/backgrounds/xfce /etc/modules-load.d
ln -sf /usr/share/customos/wallpaper.png /etc/alternatives/desktop-background
ln -sf /usr/share/customos/wallpaper.png /usr/share/images/desktop-base/desktop-background
for xf in /usr/share/backgrounds/xfce/*; do [ -f "$xf" ] && cp /usr/share/customos/wallpaper.png "$xf" || true; done
cp /usr/share/customos/wallpaper.png /usr/share/backgrounds/xfce/xfce-x.svg
cp /usr/share/customos/logo-256.png /etc/skel/.face
echo "{HOST}" > /etc/hostname
sed -i 's/^PRETTY_NAME=.*/PRETTY_NAME="{SYS_NAME}"/' /etc/os-release || true
sed -i 's/^NAME=.*/NAME="{SYS_NAME}"/' /etc/os-release || true
rm -f /etc/xdg/autostart/calamares-desktop-icon.desktop /usr/share/applications/calamares-install-debian.desktop || true
ln -sf /etc/systemd/system/custom-user-pass.service /etc/systemd/system/multi-user.target.wants/custom-user-pass.service || true
rfkill unblock all || true
systemctl enable NetworkManager 2>/dev/null || true
echo "deb http://deb.debian.org/debian trixie-backports main contrib non-free-firmware" > /etc/apt/sources.list.d/backports.list || true
apt-get update && apt-get install -y -t trixie-backports waydroid || true
echo "binder_linux" > /etc/modules-load.d/waydroid.conf || true
{wd_pre}
""")
os.chmod("config/hooks/live/010-custom.hook.chroot", 0o755)
