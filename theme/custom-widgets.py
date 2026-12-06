#!/usr/bin/env python3
import datetime, json, os, cairo, gi
gi.require_version("Gtk", "3.0"); gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GLib, Gtk

cfg = json.load(open("/usr/share/customos/config.json")) if os.path.exists("/usr/share/customos/config.json") else {}
ACC = cfg.get("colors", {}).get("accent", "#38bdf8"); SYS_N = cfg.get("system_name", "CustomOS")
WT = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
MO = ["", "Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]

CSS = f"window {{ background-color: transparent; }} .wcard {{ background-color: rgba(14, 18, 46, 0.84); border: 1.5px solid {ACC}; border-radius: 16px; padding: 10px 14px; color: #f8fafc; }} .clk {{ font-size: 26px; font-weight: bold; color: #fff; }} .dt {{ font-size: 11px; color: #cbd5e1; }} .ctitle {{ font-size: 13px; font-weight: bold; color: {ACC}; }} progressbar trough {{ min-height: 7px; border-radius: 5px; background: rgba(10,12,28,0.85); }} progressbar progress {{ min-height: 7px; border-radius: 5px; background: {ACC}; }}".encode()

def r_mem():
    d = {l.split(":")[0]: int(l.split(":")[1].strip().split()[0]) for l in open("/proc/meminfo")}
    tot = max(1, d.get("MemTotal", 1)//1024); av = d.get("MemAvailable", d.get("MemFree", 0))//1024
    return int(round((tot - av) * 100.0 / tot))

def r_cpu():
    p = [int(x) for x in open("/proc/stat").readline().split()[1:8]]
    return p[3] + p[4], sum(p)

class Widgets(Gtk.Window):
    def __init__(self):
        super().__init__(title=SYS_N); self.pi, self.pt = r_cpu()
        prov = Gtk.CssProvider(); prov.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), prov, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.set_default_size(265, -1); self.set_resizable(False); self.set_decorated(False)
        self.set_skip_taskbar_hint(True); self.set_skip_pager_hint(True); self.set_type_hint(Gdk.WindowTypeHint.DESKTOP); self.stick()
        scr = self.get_screen(); vis = scr.get_rgba_visual()
        if vis and scr.is_composited(): self.set_visual(vis); self.set_app_paintable(True); self.connect("draw", lambda w, c: (c.set_source_rgba(0,0,0,0), c.set_operator(cairo.OPERATOR_SOURCE), c.paint(), False)[-1])
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=9); self.add(box)
        c1 = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2); c1.get_style_context().add_class("wcard"); box.add(c1)
        t1 = Gtk.Label(label=SYS_N); t1.get_style_context().add_class("ctitle"); c1.pack_start(t1, False, False, 0)
        self.lc = Gtk.Label(); self.lc.get_style_context().add_class("clk"); c1.pack_start(self.lc, False, False, 0)
        self.ld = Gtk.Label(); self.ld.get_style_context().add_class("dt"); c1.pack_start(self.ld, False, False, 0)
        c2 = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6); c2.get_style_context().add_class("wcard"); box.add(c2)
        self.lcpu, self.bcpu = self.mk(c2, "CPU"); self.lram, self.bram = self.mk(c2, "RAM")
        self.tick(); GLib.timeout_add_seconds(2, self.tick); self.connect("destroy", Gtk.main_quit); self.show_all()
        mon = Gdk.Display.get_default().get_primary_monitor() or Gdk.Display.get_default().get_monitor(0)
        if mon: g = mon.get_geometry(); w, _ = self.get_size(); self.move(g.x + g.width - w - 18, g.y + 18)

    def mk(self, p, nm):
        b = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2); r = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        vl = Gtk.Label(label="0%", xalign=1); r.pack_start(Gtk.Label(label=nm, xalign=0), True, True, 0); r.pack_start(vl, False, False, 0)
        pb = Gtk.ProgressBar(); pb.set_hexpand(True); b.pack_start(r, False, False, 0); b.pack_start(pb, False, False, 0); p.pack_start(b, False, False, 0); return vl, pb

    def tick(self):
        n = datetime.datetime.now(); self.lc.set_text(n.strftime("%H:%M:%S")); self.ld.set_text(f"{WT[n.weekday()]}, {n.day}. {MO[n.month]} {n.year}")
        i, t = r_cpu(); di, dt = i - self.pi, max(1, t - self.pt); cp = max(0, min(100, int(round(100.0*(dt-di)/dt)))); self.pi, self.pt = i, t
        self.lcpu.set_text(f"{cp}%"); self.bcpu.set_fraction(cp/100.0); rp = r_mem(); self.lram.set_text(f"{rp}%"); self.bram.set_fraction(rp/100.0); return True

if __name__ == "__main__": Widgets(); Gtk.main()
