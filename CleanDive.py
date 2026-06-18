import customtkinter as ctk
from tkinter import filedialog
from send2trash import send2trash
import os
import hashlib
import json


ctk.set_appearance_mode("dark")

duplicate_checkboxes = []
duplicate_groups = []

settings = {
    "auto_scan_startup": False
}

try:
    with open("settings.json", "r") as f:
        settings = json.load(f)
except:
    pass

app = ctk.CTk()
app.title("CleanDrive")
app.geometry("900x700")

folder_var = ctk.StringVar(value="Aucun dossier sélectionné")

auto_scan_var = ctk.BooleanVar(
    value=settings["auto_scan_startup"]
)

def save_settings():

    settings["auto_scan_startup"] = auto_scan_var.get()

    with open("settings.json", "w") as f:
        json.dump(settings, f)


def get_file_hash(filepath):
    sha256 = hashlib.sha256()

    try:
        with open(filepath, "rb") as f:
            while True:
                chunk = f.read(4096)

                if not chunk:
                    break

                sha256.update(chunk)

        return sha256.hexdigest()

    except Exception:
        return None


def choose_folder():
    folder = filedialog.askdirectory(
        title="Choisissez un dossier à analyser"
    )

    if folder:
        folder_var.set(folder)
        analyze_folder()


def analyze_entire_pc():

    folder_var.set(
        os.path.expanduser("~")
    )

    analyze_folder()


def delete_selected():

    deleted = 0

    for item in duplicate_checkboxes[:]:

        checkbox = item[0]
        var = item[1]
        path = item[2]

        if var.get():

            try:

                print("Suppression :", path)

                os.remove(path)

                checkbox.destroy()

                duplicate_checkboxes.remove(item)

                deleted += 1

            except Exception as e:

                print("Erreur :", e)

    status_label.configure(
        text=f"{deleted} fichier(s) supprimé(s)"
    )

def analyze_folder():
    

    folder = folder_var.get()

    if folder == "Aucun dossier sélectionné":
        status_label.configure(
            text="Veuillez sélectionner un dossier"
        )
        return

    for checkbox, var, path in duplicate_checkboxes:
        checkbox.destroy()

    duplicate_checkboxes.clear()
    duplicate_groups.clear()

    for widget in scroll_frame.winfo_children():
        widget.destroy()

    files_by_hash = {}

    status_label.configure(text="Analyse en cours...")
    app.update()

    for root, dirs, files in os.walk(folder):

        for file in files:

            filepath = os.path.join(root, file)

            if filepath.startswith("C:\\Windows"):
                continue

            if filepath.startswith("C:\\Program Files"):
                continue

            if filepath.startswith("C:\\Program Files (x86)"):
                continue

            file_hash = get_file_hash(filepath)

            if file_hash is None:
                continue

            if file_hash not in files_by_hash:
                files_by_hash[file_hash] = []

            files_by_hash[file_hash].append(filepath)

    duplicate_count = 0
    space_saved = 0

    for hash_value, paths in files_by_hash.items():

        if len(paths) > 1:

            duplicate_groups.append([])
            duplicate_count += 1

            file_size = os.path.getsize(paths[0])
            space_saved += file_size * (len(paths) - 1)

            title = ctk.CTkLabel(
                scroll_frame,
                text=f"=== Groupe {duplicate_count} ==="
            )

            title.pack(
                anchor="w",
                padx=10,
                pady=(10, 0)
            )

            for path in paths:

                var = ctk.BooleanVar()

                checkbox = ctk.CTkCheckBox(
                    scroll_frame,
                    text=f"{os.path.basename(path)}\n{path}",
                    variable=var
                )

                checkbox.pack(
                    anchor="w",
                    padx=25,
                    pady=2
                )

                data = (checkbox, var, path)

                duplicate_checkboxes.append(data)

                duplicate_groups[-1].append(data)

    space_mb = round(
        space_saved / (1024 * 1024),
        2
    )

    status_label.configure(
        text=f"Doublons : {duplicate_count} | Espace récupérable : {space_mb} Mo"
    )


def smart_select():

    for group in duplicate_groups:

        first = True

        for checkbox, var, path in group:

            if first:

                var.set(False)
                first = False

            else:

                var.set(True)

    status_label.configure(
        text="Sélection intelligente effectuée"
    )


# Titre
main_title = ctk.CTkLabel(
    app,
    text="CleanDrive",
    font=("Arial", 32, "bold")
)
main_title.pack(pady=20)

# Dossier choisi
folder_label = ctk.CTkLabel(
    app,
    textvariable=folder_var,
    wraplength=800
)
folder_label.pack(pady=10)

# Choisir dossier
choose_btn = ctk.CTkButton(
    app,
    text="Choisir un dossier",
    command=choose_folder
)
choose_btn.pack(pady=5)

# Scan complet
full_scan_btn = ctk.CTkButton(
    app,
    text="Analyser tout le PC",
    command=analyze_entire_pc
)
full_scan_btn.pack(pady=5)

# Supprimer
delete_btn = ctk.CTkButton(
    app,
    text="Supprimer les fichiers cochés",
    command=delete_selected
)
delete_btn.pack(pady=5)

smart_btn = ctk.CTkButton(
    app,
    text="Sélection intelligente",
    command=smart_select
)

smart_btn.pack(pady=5)

# État
status_label = ctk.CTkLabel(
    app,
    text="Prêt"
)
status_label.pack(pady=10)

# Liste des doublons
scroll_frame = ctk.CTkScrollableFrame(
    app,
    width=800,
    height=450
)

scroll_frame.pack(
    padx=20,
    pady=10,
    fill="both",
    expand=True
)



def open_settings():

    settings_window = ctk.CTkToplevel(app)

    settings_window.title("Paramètres")
    settings_window.geometry("500x250")

    settings_title = ctk.CTkLabel(
        settings_window,
        text="Paramètres",
        font=("Arial", 24, "bold")
    )

    settings_title.pack(pady=20)

    auto_scan_checkbox = ctk.CTkCheckBox(
        settings_window,
        text="Analyser automatiquement au démarrage",
        variable=auto_scan_var,
        command=save_settings,
        font=("Arial", 16)
    )

    auto_scan_checkbox.pack(pady=20)


settings_btn = ctk.CTkButton(
    app,
    text="⚙ Paramètres",
    command=open_settings
)

settings_btn.pack(pady=5)



app.mainloop()



