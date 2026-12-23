"""A small, polished list-note desktop app."""

import argparse
import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


DEFAULT_FILENAME = "Default_list-Note_file.txt"


def format_filename(name):
    name = name.strip()
    if not name:
        return DEFAULT_FILENAME
    if name.lower() in {"entre", "e"}:
        return DEFAULT_FILENAME
    if not name.lower().endswith(".txt"):
        name += ".txt"
    return name


def save_notes(filename, notes, append=False):
    filename = format_filename(filename)
    mode = "a" if append else "w"
    with open(filename, mode, encoding="utf-8") as file:
        if append and os.path.getsize(filename) if os.path.exists(filename) else False:
            file.write("\n")
        file.write("\n".join(notes))
        if notes:
            file.write("\n")
    return filename


def load_notes(filename):
    with open(filename, "r", encoding="utf-8") as file:
        return [line for line in file.read().splitlines() if line.strip()]


def run_cli():
    print("LIST NOTE")
    notes = []

    while True:
        text = input("  > ").strip()
        if text.lower() == "quit":
            break
        if text:
            notes.append(text)

    name = input("Name file save list / default (entre/e): ").strip()
    append = input("Append to file instead of replace? (y/n): ").strip().lower() == "y"
    filename = save_notes(name, notes, append)
    print(f"Saved {len(notes)} items to {filename}")


class NoteApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("List Note")
        self.geometry("920x620")
        self.minsize(760, 520)

        self.bg = "#F4F7FB"
        self.surface = "#FFFFFF"
        self.primary = "#5B67F1"
        self.primary_dark = "#464FD1"
        self.text = "#202636"
        self.muted = "#7C8498"
        self.border = "#E3E8F2"
        self.danger = "#DC5A67"

        self.configure(bg=self.bg)
        self._configure_styles()
        self._build_ui()
        self._bind_shortcuts()
        self._set_status("Ready")

    def _configure_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background=self.bg)
        style.configure("Surface.TFrame", background=self.surface)
        style.configure("Title.TLabel", background=self.surface, foreground=self.text,
                        font=("Segoe UI", 22, "bold"))
        style.configure("Subtitle.TLabel", background=self.surface, foreground=self.muted,
                        font=("Segoe UI", 10))
        style.configure("Section.TLabel", background=self.surface, foreground=self.text,
                        font=("Segoe UI", 11, "bold"))

    def _build_ui(self):
        header = ttk.Frame(self, style="Surface.TFrame", padding=(28, 20, 28, 16))
        header.pack(fill="x")

        title_block = ttk.Frame(header, style="Surface.TFrame")
        title_block.pack(side="left")
        ttk.Label(title_block, text="My List", style="Title.TLabel").pack(anchor="w")
        ttk.Label(title_block, text="Capture tasks and ideas in one place",
                  style="Subtitle.TLabel").pack(anchor="w", pady=(2, 0))

        top_actions = ttk.Frame(header, style="Surface.TFrame")
        top_actions.pack(side="right", anchor="e")
        self.open_button = tk.Button(
            top_actions, text="Open", command=self.open_file,
            bg=self.surface, fg=self.text, activebackground="#EDF0F7",
            relief="solid", bd=1, highlightthickness=0,
            font=("Segoe UI", 10), padx=16, pady=8, cursor="hand2"
        )
        self.open_button.pack(side="left", padx=(0, 8))
        self.save_button = tk.Button(
            top_actions, text="Save", command=self.save_file,
            bg=self.primary, fg="#FFFFFF", activebackground=self.primary_dark,
            relief="flat", bd=0, highlightthickness=0,
            font=("Segoe UI", 10, "bold"), padx=18, pady=9, cursor="hand2"
        )
        self.save_button.pack(side="left")

        body = ttk.Frame(self, padding=(28, 18, 28, 18))
        body.pack(fill="both", expand=True)

        left = ttk.Frame(body, style="Surface.TFrame", padding=18)
        left.pack(side="left", fill="both", expand=True)

        right = ttk.Frame(body, style="Surface.TFrame", padding=18, width=260)
        right.pack(side="right", fill="y", padx=(14, 0))
        right.pack_propagate(False)

        search_row = ttk.Frame(left, style="Surface.TFrame")
        search_row.pack(fill="x", pady=(0, 12))
        ttk.Label(search_row, text="Items", style="Section.TLabel").pack(side="left")
        self.count_label = ttk.Label(search_row, text="0 items", style="Subtitle.TLabel")
        self.count_label.pack(side="right")

        list_frame = tk.Frame(left, bg=self.surface)
        list_frame.pack(fill="both", expand=True)

        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        self.items = tk.Listbox(
            list_frame, yscrollcommand=scrollbar.set,
            bg=self.surface, fg=self.text, bd=0, highlightthickness=0,
            selectbackground="#E7E9FF", selectforeground=self.primary_dark,
            font=("Segoe UI", 11), activestyle="none"
        )
        self.items.pack(side="left", fill="both", expand=True)
        scrollbar.configure(command=self.items.yview)
        self.items.bind("<<ListboxSelect>>", self.on_select)
        self.items.bind("<Delete>", lambda _event: self.delete_selected())

        add_row = tk.Frame(left, bg=self.surface)
        add_row.pack(fill="x", pady=(14, 0))
        self.entry = tk.Entry(
            add_row, bg="#F8FAFD", fg=self.text, bd=0,
            relief="flat", highlightthickness=1, highlightbackground=self.border,
            highlightcolor=self.primary, insertbackground=self.text,
            font=("Segoe UI", 11)
        )
        self.entry.pack(side="left", fill="x", expand=True, ipady=9, ipadx=10)
        self.entry.bind("<Return>", lambda _event: self.add_item())

        tk.Button(
            add_row, text="+", command=self.add_item,
            bg=self.primary, fg="#FFFFFF", activebackground=self.primary_dark,
            relief="flat", bd=0, highlightthickness=0,
            font=("Segoe UI", 16), width=3, cursor="hand2"
        ).pack(side="right", padx=(8, 0), ipady=3)

        ttk.Label(right, text="Selected item", style="Section.TLabel").pack(anchor="w")
        self.edit_var = tk.StringVar()
        self.edit_entry = tk.Entry(
            right, textvariable=self.edit_var, bg="#F8FAFD", fg=self.text,
            bd=0, relief="flat", highlightthickness=1, highlightbackground=self.border,
            highlightcolor=self.primary, insertbackground=self.text,
            font=("Segoe UI", 11)
        )
        self.edit_entry.pack(fill="x", pady=(12, 8), ipady=8, ipadx=8)
        self.edit_entry.bind("<Return>", lambda _event: self.update_selected())

        tk.Button(
            right, text="Update item", command=self.update_selected,
            bg=self.primary, fg="#FFFFFF", activebackground=self.primary_dark,
            relief="flat", bd=0, highlightthickness=0,
            font=("Segoe UI", 10, "bold"), pady=8, cursor="hand2"
        ).pack(fill="x")

        tk.Button(
            right, text="Delete item", command=self.delete_selected,
            bg="#FFF2F3", fg=self.danger, activebackground="#FFE6E8",
            relief="flat", bd=0, highlightthickness=0,
            font=("Segoe UI", 10, "bold"), pady=8, cursor="hand2"
        ).pack(fill="x", pady=(8, 0))

        ttk.Separator(right, orient="horizontal").pack(fill="x", pady=20)
        ttk.Label(right, text="File name", style="Section.TLabel").pack(anchor="w")
        self.filename_var = tk.StringVar(value=DEFAULT_FILENAME)
        tk.Entry(
            right, textvariable=self.filename_var, bg="#F8FAFD", fg=self.text,
            bd=0, relief="flat", highlightthickness=1, highlightbackground=self.border,
            highlightcolor=self.primary, insertbackground=self.text,
            font=("Segoe UI", 10)
        ).pack(fill="x", pady=(10, 0), ipady=7, ipadx=8)

        footer = tk.Frame(self, bg=self.bg)
        footer.pack(fill="x", padx=28, pady=(0, 14))
        self.status_label = tk.Label(
            footer, text="", bg=self.bg, fg=self.muted, anchor="w",
            font=("Segoe UI", 9)
        )
        self.status_label.pack(side="left")

    def _bind_shortcuts(self):
        self.bind("<Control-n>", lambda _event: self.entry.focus_set())
        self.bind("<Control-s>", lambda _event: self.save_file())
        self.bind("<Control-o>", lambda _event: self.open_file())

    def _set_status(self, message):
        self.status_label.configure(text=message)

    def _get_notes(self):
        return list(self.items.get(0, tk.END))

    def _refresh_count(self):
        count = self.items.size()
        self.count_label.configure(text=f"{count} item" if count == 1 else f"{count} items")

    def add_item(self):
        text = self.entry.get().strip()
        if not text:
            self.entry.focus_set()
            return
        self.items.insert(tk.END, text)
        self.entry.delete(0, tk.END)
        self.items.selection_clear(0, tk.END)
        self.items.selection_set(tk.END)
        self.items.activate(tk.END)
        self.items.see(tk.END)
        self.edit_var.set(text)
        self._refresh_count()
        self._set_status("Item added")

    def on_select(self, _event=None):
        selection = self.items.curselection()
        if selection:
            self.edit_var.set(self.items.get(selection[0]))

    def update_selected(self):
        selection = self.items.curselection()
        text = self.edit_var.get().strip()
        if not selection:
            self._set_status("Select an item first")
            return
        if not text:
            self._set_status("Item cannot be empty")
            return
        index = selection[0]
        self.items.delete(index)
        self.items.insert(index, text)
        self.items.selection_set(index)
        self._set_status("Item updated")

    def delete_selected(self):
        selection = self.items.curselection()
        if not selection:
            self._set_status("Select an item first")
            return
        index = selection[0]
        self.items.delete(index)
        self.edit_var.set("")
        self._refresh_count()
        self._set_status("Item deleted")

    def save_file(self):
        filename = format_filename(self.filename_var.get())
        try:
            saved = save_notes(filename, self._get_notes())
            self.filename_var.set(saved)
            self._set_status(f"Saved {len(self._get_notes())} items to {saved}")
        except OSError as error:
            messagebox.showerror("Could not save", str(error))

    def open_file(self):
        filename = filedialog.askopenfilename(
            title="Open note list",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if not filename:
            return
        try:
            notes = load_notes(filename)
            self.items.delete(0, tk.END)
            for note in notes:
                self.items.insert(tk.END, note)
            self.filename_var.set(filename)
            self.edit_var.set("")
            self._refresh_count()
            self._set_status(f"Opened {os.path.basename(filename)}")
        except (OSError, UnicodeDecodeError) as error:
            messagebox.showerror("Could not open", str(error))


def main():
    parser = argparse.ArgumentParser(description="Create and save list notes")
    parser.add_argument("--cli", action="store_true", help="use the original command-line interface")
    args = parser.parse_args()

    if args.cli:
        run_cli()
        return

    app = NoteApp()
    app.mainloop()


if __name__ == "__main__":
    main()
