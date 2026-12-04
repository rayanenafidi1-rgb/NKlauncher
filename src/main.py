import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os, threading, uuid, subprocess, shutil, re
from modpack import install_client_pack
import sys
APP_DIR = getattr(sys, "_MEIPASS",
                  os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(APP_DIR, "vendor"))
import minecraft_launcher_lib as mc

BASE = APP_DIR
USER_DATA = os.path.join(os.path.expanduser("~"), ".local", "share", "naklauncher")
GAME = os.path.expanduser("~/.minecraft")
BG = "#0b1018"
PANEL = "#111a26"
CARD = "#172434"
CYAN = "#00d9ff"
WHITE = "#edf7ff"
MUTED = "#8193a8"

root = tk.Tk()
root.title("NKLauncher")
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
    versions = ttk.Combobox(form, values=["1.21.1"],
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
                java_path = shutil.which("java")
                if not java_path:
                    raise RuntimeError("Java 21 is required. Install OpenJDK 21 first.")
                java_info = subprocess.run(
                    [java_path, "-version"], capture_output=True, text=True
                )
                java_text = java_info.stdout + java_info.stderr
                match = re.search(r'version "(\\d+)', java_text)
                if not match or int(match.group(1)) < 21:
                    raise RuntimeError("Minecraft 1.21.1 requires Java 21 or newer.")

                status.config(text="INSTALLING FABRIC...")
                fabric = mc.mod_loader.get_mod_loader("fabric")
                profile = fabric.install(ver, GAME, callback=callback)
                install_client_pack(
                    GAME,
                    lambda message: root.after(
                        0, lambda m=message: status.config(text=m.upper())
                    )
                )

                options = {
                    "username": player,
                    "uuid": uuid.uuid3(
                        uuid.NAMESPACE_DNS,
                        "OfflinePlayer:" + player
                    ).hex,
                    "token": "0",
                    "gameDirectory": GAME,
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
    heading("MOD CENTER", "Manage your Minecraft modifications.")
    def add():
        p = filedialog.askopenfilename(
            filetypes=[("Minecraft mods", "*.jar")])
        if p:
            os.makedirs(os.path.join(GAME, "mods"), exist_ok=True)
            shutil.copy2(p, os.path.join(GAME, "mods",
                                         os.path.basename(p)))
            messagebox.showinfo("NKLauncher", "Mod imported!")
    def install_pack():
        install_button.config(state="disabled")
        def task():
            try:
                fabric = mc.mod_loader.get_mod_loader("fabric")
                fabric.install("1.21.1", GAME)
                result = install_client_pack(
                    GAME,
                    lambda message: root.after(
                        0, lambda m=message: pack_status.config(text=m)
                    )
                )
                root.after(0, lambda: messagebox.showinfo(
                    "NKLauncher",
                    "Fabric and the NK 1.21.1 pack are installed!\\n"
                    "Faithful 32x is in Resource Packs; enable it in Minecraft Options."
                ))
                root.after(0, lambda: pack_status.config(text="PACK INSTALLED"))
            except Exception as error:
                root.after(0, lambda: messagebox.showerror("Pack install error", str(error)))
                root.after(0, lambda: pack_status.config(text="INSTALL FAILED"))
            finally:
                root.after(0, lambda: install_button.config(state="normal"))

        threading.Thread(target=task, daemon=True).start()

    install_button = tk.Button(
        content, text="⬇  INSTALL NK 1.21.1 FABRIC PACK",
        command=install_pack, bg=CYAN, fg="#071018",
        relief="flat", padx=20, pady=12
    )
    install_button.pack(anchor="w", pady=(0, 12))
    tk.Button(content, text="+  IMPORT MOD (.JAR)",
              command=add, bg=CYAN, fg="#071018",
              relief="flat", padx=20, pady=12).pack(anchor="w")
    pack_status = tk.Label(
        content, text="Includes Fabric API, Sodium, Lithium, FerriteCore, Entity Culling, Mod Menu and Faithful 32x.",
        fg=MUTED, bg=BG, wraplength=650, justify="left"
    )
    pack_status.pack(anchor="w", pady=15)

def skins():
    clear()
    heading("SKIN STUDIO", "Import your offline skin images.")
    def add():
        p = filedialog.askopenfilename(
            filetypes=[("PNG images", "*.png")])
        if p:
            os.makedirs(os.path.join(USER_DATA, "skins"), exist_ok=True)
            shutil.copy2(p, os.path.join(USER_DATA, "skins",
                                         os.path.basename(p)))
            messagebox.showinfo("NKLauncher", "Skin imported!")
    tk.Button(content, text="+  IMPORT SKIN (.PNG)",
              command=add, bg=CYAN, fg="#071018",
              relief="flat", padx=20, pady=12).pack(anchor="w")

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
