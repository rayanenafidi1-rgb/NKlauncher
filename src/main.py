import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os, threading, uuid, subprocess, shutil, re
from modpack import install_client_pack, search_modrinth, install_modrinth_project
import sys
APP_DIR = getattr(sys, "_MEIPASS",
                  os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(APP_DIR, "vendor"))
import minecraft_launcher_lib as mc

BASE = APP_DIR
USER_DATA = os.path.join(os.path.expanduser("~"), ".local", "share", "naklauncher")
GAME = os.path.expanduser("~/.minecraft")
VERSION_CHOICES = ["1.21.11","1.21.10","1.21.8","1.21.5","1.21.4","1.21.1","1.20.6","1.20.4","1.20.1","1.19.4","1.18.2","1.17.1","1.16.5","1.15.2","1.14.4","1.12.2","1.8.9"]

def instance_dir(version):
    path = os.path.join(USER_DATA, "instances", version)
    os.makedirs(path, exist_ok=True)
    return path

def required_java(version):
    p = tuple(int(x) for x in version.split("."))
    if p[1] <= 16: return 8
    if p[1] == 17: return 16
    if p[1] in (18, 19): return 17
    if p[1] == 20 and (len(p) < 3 or p[2] < 5): return 17
    return 21

def select_java(version):
    needed = required_java(version)
    found = {}
    for name in ("java8","java-8","java17","java-17","java21","java-21","java"):
        path = shutil.which(name)
        if path:
            result = subprocess.run([path,"-version"],capture_output=True,text=True)
            match = re.search(r'version "(\\d+)(?:\\.(\\d+))?',result.stdout+result.stderr)
            if match:
                first, second = int(match.group(1)), int(match.group(2) or 0)
                major = second if first == 1 else first
                found[major] = path
    valid = [v for v in found if v >= needed]
    if not valid:
        raise RuntimeError(f"Minecraft {version} requires Java {needed}. Detected: {sorted(found)}")
    return found[min(valid)]
BG = "#0b1018"
PANEL = "#111a26"
CARD = "#172434"
CYAN = "#00d9ff"
WHITE = "#edf7ff"
MUTED = "#8193a8"

root = tk.Tk()
root.title("NKLauncher 1.25.0")
root.geometry("1050x680")
root.minsize(900, 600)
root.configure(bg=BG)

style = ttk.Style()
style.theme_use("clam")
style.configure("TCombobox", fieldbackground=CARD,
                background=CARD, foreground=WHITE)
style.configure("Horizontal.TProgressbar",
                troughcolor=CARD, background=CYAN)

sidebar = tk.Frame(root, bg="#080d14", width=215)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

main = tk.Frame(root, bg=BG)
main.pack(side="left", fill="both", expand=True)

header = tk.Frame(main, bg=BG, height=75)
header.pack(fill="x", padx=35, pady=(20, 0))

logo_path = os.path.join(BASE, "assets", "icon.png")
logo_image = tk.PhotoImage(file=logo_path)
root.iconphoto(True, logo_image)
tk.Label(header, image=logo_image, bg=BG).pack(side="left")
tk.Label(header, text="LAUNCHER", font=("Arial", 13, "bold"),
         fg=WHITE, bg=BG).pack(side="left", padx=10)

tk.Label(header, text="OFFLINE MODE  ●",
         font=("Arial", 10, "bold"), fg=CYAN,
         bg=BG).pack(side="right")

content = tk.Frame(main, bg=BG)
content.pack(fill="both", expand=True, padx=35, pady=20)

tk.Label(sidebar, text="NK", font=("Arial", 43, "bold"),
         fg=CYAN, bg="#080d14").pack(pady=(35, 0))
tk.Label(sidebar, text="SILENT-INSPIRED EDITION",
         font=("Arial", 8, "bold"), fg=MUTED,
         bg="#080d14").pack(pady=(0, 35))

def clear():
    for w in content.winfo_children():
        w.destroy()

def heading(title, sub):
    tk.Label(content, text=title, font=("Arial", 27, "bold"),
             fg=WHITE, bg=BG).pack(anchor="w")
    tk.Label(content, text=sub, font=("Arial", 10),
             fg=MUTED, bg=BG).pack(anchor="w", pady=(5, 22))

def card(parent, title, subtitle):
    box = tk.Frame(parent, bg=CARD, padx=20, pady=18)
    tk.Label(box, text=title, font=("Arial", 14, "bold"),
             fg=WHITE, bg=CARD).pack(anchor="w")
    tk.Label(box, text=subtitle, font=("Arial", 9),
             fg=MUTED, bg=CARD).pack(anchor="w", pady=(5, 0))
    return box

def home():
    clear()
    heading("WELCOME BACK", "Your Minecraft journey starts here.")

    hero = tk.Frame(content, bg=PANEL, padx=25, pady=25)
    hero.pack(fill="x", pady=(0, 18))
    tk.Label(hero, text="NKLAUNCHER",
             font=("Arial", 25, "bold"), fg=CYAN,
             bg=PANEL).pack(anchor="w")
    tk.Label(hero, text="PLAY YOUR WAY.",
             font=("Arial", 11, "bold"), fg=WHITE,
             bg=PANEL).pack(anchor="w", pady=(5, 20))

    form = tk.Frame(hero, bg=PANEL)
    form.pack(anchor="w")

    tk.Label(form, text="PLAYER NAME", fg=MUTED,
             bg=PANEL).grid(row=0, column=0, sticky="w")
    name = tk.Entry(form, bg=CARD, fg=WHITE,
                    insertbackground=WHITE, relief="flat",
                    font=("Arial", 12), width=24)
    name.grid(row=1, column=0, padx=(0, 20), ipady=9)
    name.insert(0, "Player")

    tk.Label(form, text="VERSION", fg=MUTED,
             bg=PANEL).grid(row=0, column=1, sticky="w")
    versions = ttk.Combobox(form, values=VERSION_CHOICES,
                               state="readonly", width=18)
    versions.set("1.21.1")
    versions.grid(row=1, column=1, ipady=7)

    progress = ttk.Progressbar(hero, length=450,
                               mode="determinate")
    progress.pack(anchor="w", pady=(22, 8))
    status = tk.Label(hero, text="READY TO PLAY",
                      fg=CYAN, bg=PANEL)
    status.pack(anchor="w")

    def launch():
        player = name.get().strip()
        ver = versions.get()
        if not player:
            messagebox.showerror("NKLauncher", "Enter a player name.")
            return

        play.config(state="disabled")
        status.config(text="PREPARING MINECRAFT...")
        progress["value"] = 0

        def task():
            try:
                os.makedirs(GAME, exist_ok=True)
                callback = {
                    "setStatus": lambda s: root.after(
                        0, lambda: status.config(text=str(s))),
                    "setProgress": lambda v: root.after(
                        0, lambda: progress.config(value=v)),
                    "setMax": lambda v: None
                }
                game_dir = instance_dir(ver)
                java_path = select_java(ver)
                if not java_path:
                    raise RuntimeError("Java is not installed. Install a Java runtime compatible with this Minecraft version.")
                java_info = subprocess.run(
                    [java_path, "-version"], capture_output=True, text=True
                )
                java_text = java_info.stdout + java_info.stderr
                match = re.search(r'version "(\\d+)', java_text)
                installed_java = int(match.group(1)) if match else 0
                parts = tuple(int(x) for x in ver.split("."))
                if parts[1] <= 16:
                    required_java = 8
                elif parts[1] == 17:
                    required_java = 16
                elif parts[1] == 18 or parts[1] == 19:
                    required_java = 17
                elif parts[1] == 20 and (len(parts) < 3 or parts[2] < 5):
                    required_java = 17
                else:
                    required_java = 21
                if installed_java < required_java:
                    raise RuntimeError(
                        f"Minecraft {ver} needs Java {required_java} or newer. "
                        f"Your current Java is {installed_java}."
                    )

                status.config(text="INSTALLING FABRIC...")
                fabric = mc.mod_loader.get_mod_loader("fabric")
                profile = fabric.install(ver, GAME, callback=callback)

                options = {
                    "username": player,
                    "uuid": uuid.uuid3(
                        uuid.NAMESPACE_DNS,
                        "OfflinePlayer:" + player
                    ).hex,
                    "token": "0",
                    "gameDirectory": game_dir,
                    "executablePath": java_path,
                    "jvmArguments": ["-Xms256M", "-Xmx1536M"]
                }
                cmd = mc.command.get_minecraft_command(
                    profile, GAME, options
                )
                subprocess.Popen(cmd, cwd=GAME)
                root.after(0, lambda: status.config(
                    text="MINECRAFT STARTED"))
            except Exception as e:
                root.after(0, lambda: messagebox.showerror(
                    "Launch error", str(e)))
                root.after(0, lambda: status.config(
                    text="LAUNCH FAILED"))
            finally:
                root.after(0, lambda: play.config(state="normal"))

        threading.Thread(target=task, daemon=True).start()

    play = tk.Button(hero, text="▶   LAUNCH GAME",
                     command=launch, bg=CYAN, fg="#071018",
                     activebackground="#79edff",
                     font=("Arial", 12, "bold"),
                     relief="flat", cursor="hand2",
                     padx=22, pady=12)
    play.pack(anchor="w", pady=(15, 0))

    row = tk.Frame(content, bg=BG)
    row.pack(fill="x")
    for title, sub in [
        ("MODS", "Manage your Minecraft mods"),
        ("SKINS", "Import PNG skin files"),
        ("SETTINGS", "Launcher configuration")
    ]:
        c = card(row, title, sub)
        c.pack(side="left", fill="both", expand=True, padx=5)

def mods():
    clear()
    heading("MODRINTH MOD CENTER", "Search compatible mods and install them into version-specific instances.")
    bar = tk.Frame(content, bg=BG)
    bar.pack(fill="x", pady=8)
    query = tk.Entry(bar, bg=CARD, fg=WHITE, insertbackground=WHITE, width=25)
    query.pack(side="left", ipady=8, padx=4)
    query.insert(0, "Search mods...")
    version = ttk.Combobox(bar, values=VERSION_CHOICES, state="readonly", width=11)
    version.set("1.21.1"); version.pack(side="left", padx=4)
    loader = ttk.Combobox(bar, values=["fabric","forge","neoforge","quilt"], state="readonly", width=11)
    loader.set("fabric"); loader.pack(side="left", padx=4)
    panel = tk.Frame(content, bg=PANEL, padx=8, pady=8)
    panel.pack(fill="both", expand=True)
    table = ttk.Treeview(panel, columns=("name","description"), show="headings")
    table.heading("name", text="MOD")
    table.heading("description", text="DESCRIPTION")
    table.column("name", width=180)
    table.column("description", width=500)
    table.pack(fill="both", expand=True)
    status = tk.Label(content, text="Search Modrinth.", bg=BG, fg=MUTED)
    status.pack(anchor="w", pady=5)
    hits_by_id = {}

    def search():
        term = query.get().strip()
        if not term or term == "Search mods...":
            status.config(text="Enter a mod name.")
            return
        table.delete(*table.get_children()); hits_by_id.clear()
        status.config(text="Searching Modrinth...")
        v, l = version.get(), loader.get()
        def work():
            try:
                hits = search_modrinth(term, v, l)
                def show():
                    for hit in hits:
                        item = table.insert("", "end", values=(hit.get("title","Mod"), (hit.get("description") or "")[:160]))
                        hits_by_id[item] = hit
                    status.config(text=f"{len(hits)} compatible mods found.")
                root.after(0, show)
            except Exception as e:
                root.after(0, lambda: status.config(text=f"Search failed: {e}"))
        threading.Thread(target=work, daemon=True).start()

    def install():
        selected = table.selection()
        if not selected:
            status.config(text="Select a mod first.")
            return
        hit, v, l = hits_by_id[selected[0]], version.get(), loader.get()
        status.config(text="Downloading mod and required dependencies...")
        def work():
            try:
                filename = install_modrinth_project(hit["project_id"], v, l, os.path.join(instance_dir(v),"mods"))
                root.after(0, lambda: status.config(text="Installed: " + filename))
            except Exception as e:
                root.after(0, lambda: status.config(text=f"Install failed: {e}"))
        threading.Thread(target=work, daemon=True).start()

    buttons = tk.Frame(content, bg=BG); buttons.pack(fill="x", pady=7)
    tk.Button(buttons,text="SEARCH MODRINTH",command=search,bg=CYAN,fg="#071018",relief="flat",padx=12,pady=9).pack(side="left",padx=4)
    tk.Button(buttons,text="INSTALL SELECTED",command=install,bg=CARD,fg=WHITE,relief="flat",padx=12,pady=9).pack(side="left",padx=4)

    def import_jar():
        path = filedialog.askopenfilename(filetypes=[("Minecraft mods","*.jar")])
        if path:
            folder = os.path.join(instance_dir(version.get()),"mods")
            os.makedirs(folder,exist_ok=True)
            shutil.copy2(path,os.path.join(folder,os.path.basename(path)))
            status.config(text="Imported " + os.path.basename(path))
    tk.Button(buttons,text="IMPORT .JAR",command=import_jar,bg=CARD,fg=WHITE,relief="flat",padx=12,pady=9).pack(side="right")

def skins():
    clear()
    heading("SKIN STUDIO", "Your imported Minecraft PNG skins appear here.")
    folder = os.path.join(USER_DATA,"skins")
    os.makedirs(folder,exist_ok=True)
    gallery = tk.Frame(content,bg=BG); gallery.pack(fill="both",expand=True)
    previews = []
    def refresh():
        for w in gallery.winfo_children(): w.destroy()
        previews.clear()
        files = sorted(x for x in os.listdir(folder) if x.lower().endswith(".png"))
        if not files:
            tk.Label(gallery,text="No skins imported yet.",bg=BG,fg=MUTED).pack(anchor="w")
        for filename in files:
            row = tk.Frame(gallery,bg=CARD,padx=8,pady=8); row.pack(fill="x",pady=4)
            try:
                image = tk.PhotoImage(file=os.path.join(folder,filename))
                previews.append(image)
                tk.Label(row,image=image,bg=CARD).pack(side="left",padx=8)
            except Exception: pass
            tk.Label(row,text=filename,bg=CARD,fg=WHITE).pack(side="left")
            def remove(f=filename):
                if messagebox.askyesno("Delete skin",f"Delete {f}?"):
                    os.remove(os.path.join(folder,f)); refresh()
            tk.Button(row,text="REMOVE",command=remove,bg="#3a2630",fg=WHITE,relief="flat").pack(side="right")
    def add():
        path = filedialog.askopenfilename(filetypes=[("PNG skin","*.png")])
        if not path: return
        try:
            from PIL import Image
            with Image.open(path) as im:
                if im.format != "PNG" or im.size not in ((64,64),(64,32),(128,128),(128,64)):
                    raise ValueError("Use a Minecraft skin PNG sized 64x64, 64x32, 128x128 or 128x64.")
            shutil.copy2(path,os.path.join(folder,os.path.basename(path)))
            refresh()
        except Exception as e: messagebox.showerror("Skin import",str(e))
    tk.Button(content,text="+ IMPORT SKIN PNG",command=add,bg=CYAN,fg="#071018",relief="flat",padx=16,pady=9).pack(anchor="w",pady=8)
    refresh()

def settings():
    clear()
    heading("SETTINGS", "Your launcher configuration.")
    c = card(content, "GAME DIRECTORY", GAME)
    c.pack(fill="x", pady=8)
    c = card(content, "ACCOUNT MODE", "Offline local player")
    c.pack(fill="x", pady=8)
    c = card(content, "LAUNCHER VERSION", "NKLauncher 2.5.0")
    c.pack(fill="x", pady=8)

pages = {"HOME": home, "MODS": mods, "SKINS": skins,
         "SETTINGS": settings}

def navigate(page):
    pages[page]()

for label in pages:
    tk.Button(sidebar, text="   " + label,
              command=lambda x=label: navigate(x),
              bg="#080d14", fg=WHITE,
              activebackground="#14283a",
              activeforeground=CYAN,
              font=("Arial", 11, "bold"),
              anchor="w", relief="flat",
              padx=18, pady=17).pack(fill="x", padx=8, pady=3)

tk.Label(sidebar, text="POWERED BY NK",
         fg=MUTED, bg="#080d14",
         font=("Arial", 9)).pack(side="bottom", pady=22)

home()
root.mainloop()
