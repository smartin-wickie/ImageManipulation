import os
import hashlib
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext

# Hash function for files
def file_hash(path, block_size=65536):
    hasher = hashlib.sha256()
    try:
        with open(path, 'rb') as f:
            for block in iter(lambda: f.read(block_size), b''):
                hasher.update(block)
        return hasher.hexdigest()
    except Exception as e:
        return None

# Find duplicates in folder
def find_duplicates(folder):
    size_map = {}
    for root, _, files in os.walk(folder):
        for name in files:
            path = os.path.join(root, name)
            try:
                size = os.path.getsize(path)
                size_map.setdefault(size, []).append(path)
            except Exception:
                continue
    # Now, for each size group, check hashes
    hash_map = {}
    for paths in size_map.values():
        if len(paths) < 2:
            continue
        for path in paths:
            h = file_hash(path)
            if h:
                hash_map.setdefault(h, []).append(path)
    # For each hash group, keep shortest path, mark others for deletion
    to_delete = []
    for paths in hash_map.values():
        if len(paths) < 2:
            continue
        paths_sorted = sorted(paths, key=lambda p: (len(p), p))
        # Keep the shortest path, delete the rest
        to_delete.extend(paths_sorted[1:])
    return to_delete

# GUI Application
class DuplicateFinderApp:
    def __init__(self, root):
        self.root = root
        self.root.title('Duplicate File Finder')
        self.folder = tk.StringVar()
        self.setup_ui()

    def setup_ui(self):
        frm = tk.Frame(self.root)
        frm.pack(padx=10, pady=10, fill='x')
        tk.Label(frm, text='Folder:').pack(side='left')
        tk.Entry(frm, textvariable=self.folder, width=40).pack(side='left', padx=5)
        tk.Button(frm, text='Browse...', command=self.pick_folder).pack(side='left')
        tk.Button(frm, text='Find Duplicates', command=self.run_finder).pack(side='left', padx=5)
        # Toggle for deletion preference
        self.delete_pref = tk.StringVar(value='shortest')
        toggle_frame = tk.Frame(self.root)
        toggle_frame.pack(padx=10, pady=5, fill='x')
        tk.Label(toggle_frame, text='Flag for deletion:').pack(side='left')
        tk.Radiobutton(toggle_frame, text='Shorter paths', variable=self.delete_pref, value='shortest').pack(side='left')
        tk.Radiobutton(toggle_frame, text='Longer paths', variable=self.delete_pref, value='longest').pack(side='left')
        self.progress = tk.DoubleVar()
        self.progress_bar = tk.Scale(self.root, variable=self.progress, orient='horizontal', length=400, from_=0, to=100, showvalue=0)
        self.progress_bar.pack(padx=10, pady=5, fill='x')
        self.status = tk.StringVar()
        tk.Label(self.root, textvariable=self.status, anchor='w').pack(padx=10, fill='x')
        self.output = scrolledtext.ScrolledText(self.root, width=80, height=20)
        self.output.pack(padx=10, pady=10, fill='both', expand=True)

    def pick_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.folder.set(folder)

    def run_finder(self):
        import threading
        folder = self.folder.get()
        if not folder or not os.path.isdir(folder):
            messagebox.showerror('Error', 'Please select a valid folder.')
            return
        self.output.delete('1.0', tk.END)
        self.status.set(f'Scanning: {folder}')
        self.progress.set(0)
        self.progress_bar.config(to=100)

        def scan():
            # First, count total files
            total_files = 0
            for root, _, files in os.walk(folder):
                total_files += len(files)
            if total_files == 0:
                self.status.set('No files found.')
                return
            self.progress_bar.config(to=total_files)
            # Now, scan and update progress
            size_map = {}
            scanned = 0
            for root, _, files in os.walk(folder):
                for name in files:
                    path = os.path.join(root, name)
                    self.status.set(f'Scanning: {path}')
                    self.output.insert(tk.END, f'Scanning: {path}\n')
                    self.output.see(tk.END)
                    self.root.update_idletasks()
                    try:
                        size = os.path.getsize(path)
                        size_map.setdefault(size, []).append(path)
                    except Exception:
                        pass
                    scanned += 1
                    self.progress.set(scanned)
            # Hash step
            hash_map = {}
            scanned = 0
            hash_total = sum(len(paths) for paths in size_map.values() if len(paths) > 1)
            if hash_total == 0:
                self.status.set('No duplicates found.')
                self.output.insert(tk.END, 'No duplicates found.\n')
                self.progress.set(total_files)
                return
            self.progress_bar.config(to=hash_total)
            for paths in size_map.values():
                if len(paths) < 2:
                    continue
                for path in paths:
                    self.status.set(f'Hashing: {path}')
                    self.output.insert(tk.END, f'Hashing: {path}\n')
                    self.output.see(tk.END)
                    self.root.update_idletasks()
                    h = file_hash(path)
                    if h:
                        hash_map.setdefault(h, []).append(path)
                    scanned += 1
                    self.progress.set(scanned)
            # Find duplicates
            to_delete = []
            delete_pref = self.delete_pref.get()
            for paths in hash_map.values():
                if len(paths) < 2:
                    continue
                if delete_pref == 'shortest':
                    paths_sorted = sorted(paths, key=lambda p: (len(p), p))
                    to_delete.extend(paths_sorted[1:])
                else:
                    paths_sorted = sorted(paths, key=lambda p: (len(p), p), reverse=True)
                    to_delete.extend(paths_sorted[1:])
            self.status.set('Scan complete.')
            if not to_delete:
                self.output.insert(tk.END, 'No duplicates found.\n')
            else:
                self.output.insert(tk.END, f'Files marked for deletion ({len(to_delete)}):\n')
                for path in to_delete:
                    self.output.insert(tk.END, path + '\n')
            self.progress.set(self.progress_bar.cget('to'))

        threading.Thread(target=scan, daemon=True).start()

if __name__ == '__main__':
    root = tk.Tk()
    app = DuplicateFinderApp(root)
    root.mainloop()
