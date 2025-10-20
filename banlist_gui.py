import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
from database import SurveillanceDB
import config

class BanListGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Ban List Manager")
        self.root.geometry("900x600")
        self.db = SurveillanceDB(config.DATABASE_PATH)

        # Frame
        top_frame = tk.Frame(root)
        top_frame.pack(pady=10)

        # Buttons
        self.btn_add_face = tk.Button(top_frame, text="Add Banned Face", command=self.add_face)
        self.btn_add_face.pack(side=tk.LEFT, padx=5)

        self.btn_add_plate = tk.Button(top_frame, text="Add Banned Plate", command=self.add_plate)
        self.btn_add_plate.pack(side=tk.LEFT, padx=5)

        self.btn_delete = tk.Button(top_frame, text="Delete Selected", command=self.delete_selected)
        self.btn_delete.pack(side=tk.LEFT, padx=5)

        # Table
        columns = ("ID", "Type", "Label", "Notes", "Image Path")
        self.tree = ttk.Treeview(root, columns=columns, show="headings", height=18)
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.load_banlist()

    def load_banlist(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        banlist = self.db.get_banlist()
        for item in banlist:
            self.tree.insert("", tk.END, values=item)

    def add_face(self):
        file_path = filedialog.askopenfilename(title="Select Face Image", filetypes=[("Images", "*.jpg *.png")])
        if not file_path:
            return
        save_path = os.path.join("data/banned_faces", os.path.basename(file_path))
        shutil.copy(file_path, save_path)
        self.db.add_ban_item("face", os.path.basename(file_path), "Banned Face", "", save_path)
        messagebox.showinfo("Success", "Face added to ban list.")
        self.load_banlist()

    def add_plate(self):
        file_path = filedialog.askopenfilename(title="Select Plate Image", filetypes=[("Images", "*.jpg *.png")])
        if not file_path:
            return
        save_path = os.path.join("data/banned_plates", os.path.basename(file_path))
        shutil.copy(file_path, save_path)
        self.db.add_ban_item("plate", os.path.basename(file_path), "Banned Plate", "", save_path)
        messagebox.showinfo("Success", "Plate added to ban list.")
        self.load_banlist()

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No selection", "Select an item to delete.")
            return
        item = self.tree.item(selected[0])
        ban_id = item["values"][0]
        self.db.delete_ban_item(ban_id)
        self.load_banlist()

if __name__ == "__main__":
    root = tk.Tk()
    gui = BanListGUI(root)
    root.mainloop()

