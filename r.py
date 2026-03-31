import os
import hashlib
import re
import random
import string
import tkinter as tk
from tkinter import messagebox, simpledialog

BASE_PATH = os.path.join(os.path.expanduser("~"), "Desktop")

# =========================
# HASH PASSWORD
# =========================
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# =========================
# RECOVERY KEY
# =========================
def generate_recovery_key():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

# =========================
# PASSWORD CHECK
# =========================
def is_strong_password(password):
    if len(password) < 8:
        return False
    if not re.search(r"[A-Z]", password):
        return False
    if not re.search(r"[a-z]", password):
        return False
    if not re.search(r"[0-9]", password):
        return False
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False
    return True

# =========================
# SAVE PASSWORD
# =========================
def save_password(path, folder, pwd):
    recovery_key = generate_recovery_key()
    with open(os.path.join(path, f"{folder}_pass.txt"), "w") as f:
        f.write(hash_password(pwd) + "\n")
        f.write(recovery_key)

    messagebox.showinfo("Recovery Key", f"Save this key:\n{recovery_key}")

# =========================
# VERIFY PASSWORD
# =========================
def verify_password(path, folder, pwd):
    try:
        with open(os.path.join(path, f"{folder}_pass.txt"), "r") as f:
            return f.readline().strip() == hash_password(pwd)
    except:
        return False

# =========================
# RECOVER PASSWORD
# =========================
def recover_password(path, folder):
    try:
        file_path = os.path.join(path, f"{folder}_pass.txt")
        with open(file_path, "r") as f:
            lines = f.readlines()
            stored_key = lines[1].strip()

        user_key = simpledialog.askstring("Recovery", "Enter Recovery Key:")

        if user_key == stored_key:
            while True:
                new_pwd = simpledialog.askstring("New Password", "Enter new password:", show="*")
                if is_strong_password(new_pwd):
                    with open(file_path, "w") as f:
                        f.write(hash_password(new_pwd) + "\n")
                        f.write(stored_key)
                    messagebox.showinfo("Success", "Password Reset Successful")
                    return True
                else:
                    messagebox.showerror("Error", "Weak Password")
        else:
            messagebox.showerror("Error", "Invalid Recovery Key")
    except:
        messagebox.showerror("Error", "Recovery Failed")
    return False

# =========================
# CREATE FOLDER
# =========================
def create_folder():
    folder = simpledialog.askstring("Input", "Enter folder name:")
    if not folder:
        return

    path = os.path.join(BASE_PATH, folder)

    if not os.path.exists(path):
        os.mkdir(path)
        messagebox.showinfo("Success", f"Created at {path}")
    else:
        messagebox.showwarning("Warning", "Folder exists")

# =========================
# LOCK DESKTOP FOLDER
# =========================
def lock_folder():
    folder = simpledialog.askstring("Input", "Enter folder name:")
    if not folder:
        return

    full_path = os.path.join(BASE_PATH, folder)

    if not os.path.exists(full_path):
        messagebox.showerror("Error", "Folder not found")
        return

    while True:
        pwd = simpledialog.askstring("Password", "Set password:", show="*")
        if pwd and is_strong_password(pwd):
            break
        else:
            messagebox.showerror("Error", "Weak password")

    save_password(BASE_PATH, folder, pwd)

    locked_name = folder + "_LOCKED"
    locked_path = os.path.join(BASE_PATH, locked_name)

    os.rename(full_path, locked_path)
    os.system(f'attrib +h "{locked_path}"')

    messagebox.showinfo("Locked", f"{locked_name} Locked")

# =========================
# LOCK EXTERNAL FOLDER
# =========================
def lock_external_folder():
    full_path = simpledialog.askstring("External Lock", "Enter FULL folder path:")

    if not full_path or not os.path.exists(full_path):
        messagebox.showerror("Error", "Invalid path")
        return

    folder = os.path.basename(full_path)
    path = os.path.dirname(full_path)

    while True:
        pwd = simpledialog.askstring("Password", "Set password:", show="*")
        if pwd and is_strong_password(pwd):
            break
        else:
            messagebox.showerror("Error", "Weak password")

    save_password(path, folder, pwd)

    locked_name = folder + "_LOCKED"
    locked_path = os.path.join(path, locked_name)

    os.rename(full_path, locked_path)
    os.system(f'attrib +h "{locked_path}"')

    messagebox.showinfo("Locked", f"{locked_name} Locked")

# =========================
# GET LOCKED FOLDERS
# =========================
def get_locked_folders():
    return [
        f for f in os.listdir(BASE_PATH)
        if f.endswith("_LOCKED") and os.path.isdir(os.path.join(BASE_PATH, f))
    ]

# =========================
# SHOW LOCKED
# =========================
def show_locked():
    folders = get_locked_folders()
    if not folders:
        messagebox.showinfo("Info", "No locked folders")
        return

    messagebox.showinfo("Locked Folders", "\n".join(folders))

# =========================
# FILE MANAGER GUI (AUTO LOCK)
# =========================
def open_file_manager(folder_path):
    fm = tk.Toplevel()
    fm.title("File Manager")
    fm.geometry("400x400")

    tk.Label(fm, text="📂 File Manager", font=("Arial", 14)).pack(pady=10)

    file_listbox = tk.Listbox(fm, width=40, height=10)
    file_listbox.pack(pady=10)

    def refresh_files():
        file_listbox.delete(0, tk.END)
        files = os.listdir(folder_path)
        for f in files:
            file_listbox.insert(tk.END, f)

    def create_file():
        name = simpledialog.askstring("Create File", "Enter file name:")
        if name:
            with open(os.path.join(folder_path, name), "w") as f:
                content = simpledialog.askstring("Content", "Enter file content:")
                f.write(content if content else "")
            refresh_files()

    def view_file():
        selected = file_listbox.get(tk.ACTIVE)
        if selected:
            path = os.path.join(folder_path, selected)
            if os.path.isfile(path):
                with open(path, "r") as f:
                    content = f.read()
                messagebox.showinfo("File Content", content)

    def edit_file():
        selected = file_listbox.get(tk.ACTIVE)
        if selected:
            path = os.path.join(folder_path, selected)
            if os.path.isfile(path):
                new_content = simpledialog.askstring("Edit", "Enter new content:")
                if new_content:
                    with open(path, "a") as f:
                        f.write("\n" + new_content)
                refresh_files()

    # 🔒 AUTO LOCK ON CLOSE
    def on_close():
        parent = os.path.dirname(folder_path)
        name = os.path.basename(folder_path)

        locked_name = name + "_LOCKED"
        locked_path = os.path.join(parent, locked_name)

        os.rename(folder_path, locked_path)
        os.system(f'attrib +h "{locked_path}"')

        messagebox.showinfo("Auto Lock", f"{locked_name} Locked Automatically")
        fm.destroy()

    fm.protocol("WM_DELETE_WINDOW", on_close)

    tk.Button(fm, text="🔄 Refresh", command=refresh_files).pack(pady=2)
    tk.Button(fm, text="➕ Create File", command=create_file).pack(pady=2)
    tk.Button(fm, text="👁️ View File", command=view_file).pack(pady=2)
    tk.Button(fm, text="✏️ Edit File", command=edit_file).pack(pady=2)

    refresh_files()

# =========================
# UNLOCK
# =========================
def unlock_folder():
    folders = get_locked_folders()

    if not folders:
        messagebox.showerror("Error", "No locked folders")
        return

    folder = simpledialog.askstring("Unlock", f"Choose:\n{folders}")
    if folder not in folders:
        return

    original = folder.replace("_LOCKED", "")

    choice = messagebox.askquestion("Unlock", "Forgot password?")

    if choice == "no":
        pwd = simpledialog.askstring("Password", "Enter password:", show="*")
        if not verify_password(BASE_PATH, original, pwd):
            messagebox.showerror("Error", "Wrong password")
            return
    else:
        if not recover_password(BASE_PATH, original):
            return

    full_path = os.path.join(BASE_PATH, folder)
    os.system(f'attrib -h "{full_path}"')

    original_path = os.path.join(BASE_PATH, original)
    os.rename(full_path, original_path)

    messagebox.showinfo("Unlocked", f"{original} Unlocked")

    open_file_manager(original_path)

# =========================
# DELETE LOCKED
# =========================
def delete_locked():
    folders = get_locked_folders()

    if not folders:
        messagebox.showinfo("Info", "No locked folders")
        return

    confirm = messagebox.askyesno("Confirm", "Delete ALL locked folders?")
    if not confirm:
        return

    for folder in folders:
        path = os.path.join(BASE_PATH, folder)
        os.system(f'attrib -h "{path}"')
        os.system(f'rmdir /s /q "{path}"')

    messagebox.showinfo("Done", "All deleted")

# =========================
# GUI
# =========================
root = tk.Tk()
root.title("Secure Folder System")
root.geometry("400x450")

tk.Label(root, text="🔐 Secure Folder System", font=("Arial", 16)).pack(pady=20)

tk.Button(root, text="Create Folder", width=25, command=create_folder).pack(pady=5)
tk.Button(root, text="Lock Folder", width=25, command=lock_folder).pack(pady=5)
tk.Button(root, text="Lock External Folder", width=25, command=lock_external_folder).pack(pady=5)
tk.Button(root, text="Unlock Folder", width=25, command=unlock_folder).pack(pady=5)
tk.Button(root, text="Show Locked Folders", width=25, command=show_locked).pack(pady=5)
tk.Button(root, text="Delete Locked Folders", width=25, command=delete_locked).pack(pady=5)
tk.Button(root, text="Exit", width=25, command=root.quit).pack(pady=20)

root.mainloop()
