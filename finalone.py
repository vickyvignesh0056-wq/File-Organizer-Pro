

# Import the os module for interacting with the operating system (file/folder operations)
import os
# Import shutil for high-level file operations like copying and moving
import shutil
# Import tkinter for GUI creation
import tkinter as tk
# Import specific tkinter modules for dialogs, messages, and themed widgets
from tkinter import filedialog, messagebox, ttk
# Import Path from pathlib for object-oriented file path handling (not used in this code)
from pathlib import Path
# Import datetime for working with dates and times
from datetime import datetime


 
# Name of the log file where actions will be recorded
log_file = "log.txt"

# Default file categories and their associated file extensions
categories = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp"],  # Image file types
    "Docs": [".pdf", ".txt", ".docx", ".xlsx"],              # Document file types
    "Videos": [".mp4", ".avi", ".mov", ".mkv"],             # Video file types
    "Audio": [".mp3", ".wav", ".flac", ".aac"],             # Audio file types
    "Archives": [".zip", ".rar", ".7z", ".tar"]             # Archive file types
}

# Class to manage undo and redo operations for file actions
class UndoSystem:
        def __init__(self):
            # Stack to keep track of operations for undo
            self.undo_stack = []
            # Stack to keep track of operations for redo
            self.redo_stack = []
        
        def add_operation(self, operation_type, source, destination, original_path=None):
            """
            Add an operation to the undo stack.
            operation_type: Type of operation (e.g., 'add', 'delete', 'organize', etc.)
            source: Source file path
            destination: Destination file path
            original_path: Original path before the operation (used for some undos)
            """
            self.undo_stack.append({
                'type': operation_type,
                'source': source,
                'destination': destination,
                'original_path': original_path,
                'timestamp': datetime.now()  # Record the time of the operation
            })
            # Clear redo stack because a new operation invalidates the redo history
            self.redo_stack.clear()
        
        def undo(self):
            """
            Pop and return the last operation for undo.
            Returns None if there is nothing to undo.
            """
            if self.undo_stack:
                return self.undo_stack.pop()
            return None
        
        def redo(self):
            """
            Pop and return the last operation for redo.
            Returns None if there is nothing to redo.
            """
            if self.redo_stack:
                return self.redo_stack.pop()
            return None
        
        def add_to_redo(self, operation):
            """
            Add an operation to the redo stack.
            """
            self.redo_stack.append(operation)
        

        def can_undo(self):
            # Return True if there are operations to undo
            return len(self.undo_stack) > 0
        
        def can_redo(self):
            # Return True if there are operations to redo
            return len(self.redo_stack) > 0
        
        def get_undo_count(self):
            # Return the number of undoable operations
            return len(self.undo_stack)
        
        def get_redo_count(self):
            # Return the number of redoable operations
            return len(self.redo_stack)
        
        def clear(self):
            # Clear both undo and redo stacks
            self.undo_stack.clear()
            self.redo_stack.clear()


# Create a global instance of the UndoSystem
undo_system = UndoSystem()

# Function to write a message to the log file with a timestamp
def log(msg):
    try:
        with open(log_file, "a") as f:
            f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
    except:
        # Ignore errors if logging fails
        pass


# Function to handle duplicate file names by adding a number suffix
def handle_duplicate(dest_path):
    """
    If a file with the same name exists, add a number to the filename until a unique name is found.
    Returns the new unique file path.
    """
    if not os.path.exists(dest_path):
        return dest_path
    
    base, ext = os.path.splitext(dest_path)  # Split filename and extension
    counter = 1
    while True:
        new_path = f"{base}_{counter}{ext}"
        if not os.path.exists(new_path):
            return new_path
        counter += 1


class FileOrganizerGUI:
        def __init__(self, root):
            self.root = root
            self.root.title("File Organizer Pro")
            self.root.geometry("1000x750")
            self.root.configure(bg="#f0f0f0")
            
            self.folder_path = None
            self.sort_by = tk.StringVar(value="name")
            self.is_organizing = False
            
            self.create_widgets()
        
        def create_widgets(self):
            # Top frame - Folder selection
            top_frame = ttk.Frame(self.root)
            top_frame.pack(fill=tk.X, padx=10, pady=10)
            
            ttk.Label(top_frame, text="Selected Folder:").pack(side=tk.LEFT)
            self.folder_label = ttk.Label(top_frame, text="No folder selected", foreground="red")
            self.folder_label.pack(side=tk.LEFT, padx=5)
            ttk.Button(top_frame, text="Browse Folder", command=self.browse_folder).pack(side=tk.LEFT, padx=5)
            
            # Main container
            main_frame = ttk.Frame(self.root)
            main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
            
            # Left panel - Categories
            left_frame = ttk.LabelFrame(main_frame, text="Categories", padding=10)
            left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
            
            self.categories_tree = ttk.Treeview(left_frame, height=15, columns=("Extensions",), show="tree headings")
            self.categories_tree.column("#0", width=120)
            self.categories_tree.column("Extensions", width=150)
            self.categories_tree.heading("#0", text="Category")
            self.categories_tree.heading("Extensions", text="Extensions")
            self.categories_tree.pack(fill=tk.BOTH, expand=True)
            
            scrollbar = ttk.Scrollbar(left_frame, orient=tk.VERTICAL, command=self.categories_tree.yview)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            self.categories_tree.configure(yscrollcommand=scrollbar.set)
            
            # Right panel - Files and Controls
            right_frame = ttk.Frame(main_frame)
            right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
            
            # Sort options
            sort_frame = ttk.LabelFrame(right_frame, text="Sort Options", padding=5)
            sort_frame.pack(fill=tk.X, pady=(0, 5))
            
            ttk.Radiobutton(sort_frame, text="By Name", variable=self.sort_by, value="name", command=self.refresh_display).pack(side=tk.LEFT)
            ttk.Radiobutton(sort_frame, text="By Size", variable=self.sort_by, value="size", command=self.refresh_display).pack(side=tk.LEFT, padx=5)
            ttk.Radiobutton(sort_frame, text="By Date", variable=self.sort_by, value="date", command=self.refresh_display).pack(side=tk.LEFT)
            
            # Files display
            files_frame = ttk.LabelFrame(right_frame, text="Files in Folder", padding=10)
            files_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 5))
            
            self.files_tree = ttk.Treeview(files_frame, height=15, columns=("Size", "Modified"), show="tree headings")
            self.files_tree.column("#0", width=200)
            self.files_tree.column("Size", width=80)
            self.files_tree.column("Modified", width=120)
            self.files_tree.heading("#0", text="File Name")
            self.files_tree.heading("Size", text="Size (KB)")
            self.files_tree.heading("Modified", text="Modified")
            self.files_tree.pack(fill=tk.BOTH, expand=True)
            
            scrollbar2 = ttk.Scrollbar(files_frame, orient=tk.VERTICAL, command=self.files_tree.yview)
            scrollbar2.pack(side=tk.RIGHT, fill=tk.Y)
            self.files_tree.configure(yscrollcommand=scrollbar2.set)
            
            # Progress bar frame
            progress_frame = ttk.Frame(right_frame)
            progress_frame.pack(fill=tk.X, pady=(0, 5))
            
            self.progress_var = tk.DoubleVar()
            self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100, mode='determinate')
            self.progress_bar.pack(fill=tk.X)
            
            self.progress_label = ttk.Label(progress_frame, text="Ready", font=("Arial", 9))
            self.progress_label.pack(anchor=tk.W)
            
            # Buttons frame
            button_frame = ttk.LabelFrame(right_frame, text="Actions", padding=10)
            button_frame.pack(fill=tk.X)
            
            ttk.Button(button_frame, text="Organize Files", command=self.organize_files).pack(side=tk.LEFT, padx=2)
            ttk.Button(button_frame, text="Restore to Normal", command=self.restore_to_normal).pack(side=tk.LEFT, padx=2)
            ttk.Button(button_frame, text="Add File", command=self.add_file).pack(side=tk.LEFT, padx=2)
            ttk.Button(button_frame, text="Delete File", command=self.delete_file).pack(side=tk.LEFT, padx=2)
            ttk.Button(button_frame, text="Add Category", command=self.add_category).pack(side=tk.LEFT, padx=2)
            ttk.Button(button_frame, text="Edit Category", command=self.edit_category).pack(side=tk.LEFT, padx=2)
            ttk.Button(button_frame, text="Delete Category", command=self.delete_category).pack(side=tk.LEFT, padx=2)
            ttk.Button(button_frame, text="Search File", command=self.search_file).pack(side=tk.LEFT, padx=2)
            ttk.Button(button_frame, text="Rename File", command=self.rename_file).pack(side=tk.LEFT, padx=2)
            
            # Undo/Redo buttons frame
            undo_frame = ttk.Frame(right_frame)
            undo_frame.pack(fill=tk.X, pady=(5, 0))
            
            self.undo_btn = ttk.Button(undo_frame, text="Undo (0)", command=self.undo_action)
            self.undo_btn.pack(side=tk.LEFT, padx=2)
            
            self.redo_btn = ttk.Button(undo_frame, text="Redo (0)", command=self.redo_action)
            self.redo_btn.pack(side=tk.LEFT, padx=2)
            
            ttk.Button(undo_frame, text="Clear History", command=self.clear_undo_history).pack(side=tk.LEFT, padx=2)
            
            # Status bar
            self.status_var = tk.StringVar(value="Ready")
            status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN)
            status_bar.pack(fill=tk.X, side=tk.BOTTOM)
            
            self.update_categories()
            self.update_undo_buttons()
        
        def update_undo_buttons(self):
            """Update undo/redo button states"""
            undo_count = undo_system.get_undo_count()
            redo_count = undo_system.get_redo_count()
            
            self.undo_btn.config(text=f"Undo ({undo_count})")
            self.redo_btn.config(text=f"Redo ({redo_count})")
            
            self.undo_btn.state(['!disabled'] if undo_count > 0 else ['disabled'])
            self.redo_btn.state(['!disabled'] if redo_count > 0 else ['disabled'])
        
        def browse_folder(self):
            path = filedialog.askdirectory(title="Select Folder")
            if path:
                self.folder_path = path
                self.folder_label.config(text=path, foreground="green")
                self.refresh_display()
                self.status_var.set(f"Folder selected: {path}")
        
        def refresh_display(self):
            self.update_categories()
            self.update_files()
        
        def update_categories(self):
            self.categories_tree.delete(*self.categories_tree.get_children())
            for cat, exts in sorted(categories.items()):
                ext_str = ", ".join(exts)
                self.categories_tree.insert("", "end", text=cat, values=(ext_str,))
        
        def update_files(self):
            self.files_tree.delete(*self.files_tree.get_children())
            
            if not self.folder_path or not os.path.exists(self.folder_path):
                return
            
            files_data = []
            try:
                for file in os.listdir(self.folder_path):
                    full_path = os.path.join(self.folder_path, file)
                    if os.path.isfile(full_path):
                        size_kb = os.path.getsize(full_path) / 1024
                        mod_time = datetime.fromtimestamp(os.path.getmtime(full_path)).strftime("%Y-%m-%d %H:%M")
                        files_data.append((file, size_kb, mod_time, full_path))
            except:
                pass
            
            # Sort files
            sort_key = self.sort_by.get()
            if sort_key == "name":
                files_data.sort(key=lambda x: x[0])  # ASCII sorting
            elif sort_key == "size":
                files_data.sort(key=lambda x: x[1], reverse=True)
            elif sort_key == "date":
                files_data.sort(key=lambda x: x[2], reverse=True)
            
            for file, size, mod_time, _ in files_data:
                self.files_tree.insert("", "end", text=file, values=(f"{size:.2f}", mod_time))
        
        def update_progress(self, current, total, message=""):
            """Update progress bar"""
            if total > 0:
                percentage = (current / total) * 100
                self.progress_var.set(percentage)
                self.progress_label.config(text=f"{message} {current}/{total} ({percentage:.1f}%)")
                self.root.update_idletasks()
        
        def organize_files(self):
            if not self.folder_path:
                messagebox.showerror("Error", "Please select a folder first!")
                return
            
            if self.is_organizing:
                messagebox.showwarning("Warning", "Organization in progress...")
                return
            
            self.is_organizing = True
            moved_count = 0
            duplicate_count = 0
            
            try:
                # Get all files to organize
                files_to_organize = []
                for file in os.listdir(self.folder_path):
                    full_path = os.path.join(self.folder_path, file)
                    if os.path.isfile(full_path):
                        files_to_organize.append((file, full_path))
                
                total_files = len(files_to_organize)
                if total_files == 0:
                    messagebox.showinfo("Info", "No files to organize!")
                    self.is_organizing = False
                    return
                
                # Create category folders
                for cat in categories:
                    path = os.path.join(self.folder_path, cat)
                    if not os.path.exists(path):
                        os.mkdir(path)
                
                # Move files with progress
                for idx, (file, full) in enumerate(files_to_organize):
                    self.update_progress(idx, total_files, "Organizing:")
                    
                    if os.path.isfile(full):
                        for cat in categories:
                            for ext in categories[cat]:
                                if file.lower().endswith(ext):
                                    dest = os.path.join(self.folder_path, cat, file)
                                    
                                    # Handle duplicates
                                    original_dest = dest
                                    if os.path.exists(dest):
                                        dest = handle_duplicate(dest)
                                        duplicate_count += 1
                                    
                                    try:
                                        shutil.move(full, dest)
                                        undo_system.add_operation('organize', dest, full, original_dest)
                                        log(f"Moved {file} to {cat}")
                                        moved_count += 1
                                    except Exception as e:
                                        log(f"Error moving {file}: {str(e)}")
                                    break
                
                self.progress_var.set(100)
                self.progress_label.config(text=f"Complete! Organized {moved_count} files, {duplicate_count} duplicates handled")
                
                messagebox.showinfo("Success", f"Organized {moved_count} files!\n{duplicate_count} duplicate(s) handled.")
                self.status_var.set(f"Organized {moved_count} files, {duplicate_count} duplicates")
                self.refresh_display()
                self.update_undo_buttons()
                
            except Exception as e:
                messagebox.showerror("Error", str(e))
            finally:
                self.is_organizing = False
        
        def restore_to_normal(self):
            if not self.folder_path:
                messagebox.showerror("Error", "Please select a folder first!")
                return
            
            if not messagebox.askyesno("Confirm", "This will move all files from category folders back to the main folder. Continue?"):
                return
            
            restored_count = 0
            duplicate_count = 0
            
            try:
                # Get all category folders
                for cat in categories:
                    cat_path = os.path.join(self.folder_path, cat)
                    if os.path.exists(cat_path) and os.path.isdir(cat_path):
                        # Move all files from category folder to main folder
                        for file in os.listdir(cat_path):
                            full = os.path.join(cat_path, file)
                            if os.path.isfile(full):
                                dest = os.path.join(self.folder_path, file)
                                
                                # Handle duplicate file names
                                original_dest = dest
                                if os.path.exists(dest):
                                    dest = handle_duplicate(dest)
                                    duplicate_count += 1
                                
                                try:
                                    shutil.move(full, dest)
                                    undo_system.add_operation('restore', dest, full, original_dest)
                                    log(f"Restored {file} to main folder")
                                    restored_count += 1
                                except Exception as e:
                                    log(f"Error restoring {file}: {str(e)}")
                        
                        # Remove empty category folder
                        try:
                            os.rmdir(cat_path)
                        except:
                            pass
                
                messagebox.showinfo("Success", f"Restored {restored_count} files to normal!\n{duplicate_count} duplicate(s) handled.")
                self.status_var.set(f"Restored {restored_count} files")
                self.refresh_display()
                self.update_undo_buttons()
            except Exception as e:
                messagebox.showerror("Error", str(e))
        
        def add_file(self):
            if not self.folder_path:
                messagebox.showerror("Error", "Please select a folder first!")
                return
            
            file_path = filedialog.askopenfilename(title="Select File to Add")
            if file_path:
                try:
                    file_name = os.path.basename(file_path)
                    dest = os.path.join(self.folder_path, file_name)
                    
                    # Handle duplicates
                    if os.path.exists(dest):
                        response = messagebox.askyesno("Duplicate", "File exists. Overwrite?")
                        if not response:
                            return
                        dest = handle_duplicate(dest)
                    
                    shutil.copy2(file_path, dest)
                    undo_system.add_operation('add', file_path, dest)
                    log(f"Added file: {file_name}")
                    messagebox.showinfo("Success", "File added successfully!")
                    self.refresh_display()
                    self.update_undo_buttons()
                except Exception as e:
                    messagebox.showerror("Error", str(e))
        
        def delete_file(self):
            selected = self.files_tree.selection()
            if not selected:
                messagebox.showerror("Error", "Select a file to delete")
                return
            
            file_name = self.files_tree.item(selected[0])["text"]
            file_path = os.path.join(self.folder_path, file_name)
            
            if messagebox.askyesno("Confirm", f"Delete '{file_name}'?"):
                try:
                    # Create a backup before deleting
                    backup_path = file_path + ".bak"
                    shutil.copy2(file_path, backup_path)
                    
                    os.remove(file_path)
                    undo_system.add_operation('delete', backup_path, file_path)
                    log(f"Deleted file: {file_name}")
                    messagebox.showinfo("Success", "File deleted!")
                    self.refresh_display()
                    self.update_undo_buttons()
                except Exception as e:
                    messagebox.showerror("Error", str(e))
        
        def rearrange_files(self):
            if not self.folder_path:
                messagebox.showerror("Error", "Please select a folder first!")
                return
            
            dialog = tk.Toplevel(self.root)
            dialog.title("Sort Options")
            dialog.geometry("300x150")
            
            ttk.Label(dialog, text="Select sort method:", font=("Arial", 11)).pack(pady=10)
            
            rearrange_method = tk.StringVar(value="name")
            
            ttk.Radiobutton(dialog, text="Sort by Name", variable=rearrange_method, value="name").pack(anchor=tk.W, padx=20)
            ttk.Radiobutton(dialog, text="Sort by Size", variable=rearrange_method, value="size").pack(anchor=tk.W, padx=20)
            ttk.Radiobutton(dialog, text="Sort by Date", variable=rearrange_method, value="date").pack(anchor=tk.W, padx=20)
            
            def apply_rearrange():
                method = rearrange_method.get()
                try:
                    files = [f for f in os.listdir(self.folder_path) if os.path.isfile(os.path.join(self.folder_path, f))]
                    
                    if method == "name":
                        files.sort()  # ASCII sorting (default)
                    elif method == "size":
                        files.sort(key=lambda x: os.path.getsize(os.path.join(self.folder_path, x)))
                    elif method == "date":
                        files.sort(key=lambda x: os.path.getmtime(os.path.join(self.folder_path, x)))
                    
                    # Rename files with prefix to rearrange
                    temp_prefix = "_temp_sort_"
                    for i, f in enumerate(files):
                        old_path = os.path.join(self.folder_path, f)
                        new_path = os.path.join(self.folder_path, f"{temp_prefix}{i:05d}_{f}")
                        os.rename(old_path, new_path)
                    
                    # Remove prefix to get final order
                    for f in os.listdir(self.folder_path):
                        if f.startswith(temp_prefix):
                            old_path = os.path.join(self.folder_path, f)
                            new_name = f[len(temp_prefix)+5:]
                            new_path = os.path.join(self.folder_path, new_name)
                            os.rename(old_path, new_path)
                    
                    log(f"Rearranged files by: {method}")
                    messagebox.showinfo("Success", "Files rearranged successfully!")
                    self.refresh_display()
                    dialog.destroy()
                except Exception as e:
                    messagebox.showerror("Error", str(e))
            
            ttk.Button(dialog, text="Apply", command=apply_rearrange).pack(pady=10)
        
        def add_category(self):
            dialog = tk.Toplevel(self.root)
            dialog.title("Add Category")
            dialog.geometry("350x150")
            
            ttk.Label(dialog, text="Category Name:").pack(pady=5)
            name_entry = ttk.Entry(dialog, width=40)
            name_entry.pack(pady=5)
            
            ttk.Label(dialog, text="Extensions (comma-separated):").pack(pady=5)
            ext_entry = ttk.Entry(dialog, width=40)
            ext_entry.pack(pady=5)
            
            def save():
                try:
                    name = name_entry.get().strip()
                    exts = ext_entry.get().strip()
                    
                    if not name:
                        messagebox.showerror("Error", "Category name cannot be empty")
                        return
                    if not exts:
                        messagebox.showerror("Error", "Extensions cannot be empty")
                        return
                    if name in categories:
                        messagebox.showerror("Error", "Category already exists")
                        return
                    
                    categories[name] = [e.strip().lower() for e in exts.split(",")]
                    log(f"Added category: {name}")
                    messagebox.showinfo("Success", "Category added!")
                    self.update_categories()
                    dialog.destroy()
                except Exception as e:
                    messagebox.showerror("Error", str(e))
            
            ttk.Button(dialog, text="Save", command=save).pack(pady=10)
        
        def edit_category(self):
            selected = self.categories_tree.selection()
            if not selected:
                messagebox.showerror("Error", "Select a category to edit")
                return
            
            cat_name = self.categories_tree.item(selected[0])["text"]
            
            dialog = tk.Toplevel(self.root)
            dialog.title(f"Edit {cat_name}")
            dialog.geometry("350x150")
            
            ttk.Label(dialog, text="Extensions (comma-separated):").pack(pady=5)
            ext_entry = ttk.Entry(dialog, width=40)
            ext_entry.insert(0, ", ".join(categories[cat_name]))
            ext_entry.pack(pady=5)
            
            def save():
                try:
                    exts = ext_entry.get().strip()
                    if not exts:
                        messagebox.showerror("Error", "Extensions cannot be empty")
                        return
                    
                    categories[cat_name] = [e.strip().lower() for e in exts.split(",")]
                    log(f"Updated category: {cat_name}")
                    messagebox.showinfo("Success", "Category updated!")
                    self.update_categories()
                    dialog.destroy()
                except Exception as e:
                    messagebox.showerror("Error", str(e))
            
            ttk.Button(dialog, text="Save", command=save).pack(pady=10)
        
        def delete_category(self):
            selected = self.categories_tree.selection()
            if not selected:
                messagebox.showerror("Error", "Select a category to delete")
                return
            
            cat_name = self.categories_tree.item(selected[0])["text"]
            
            if messagebox.askyesno("Confirm", f"Delete category '{cat_name}'?"):
                try:
                    del categories[cat_name]
                    log(f"Deleted category: {cat_name}")
                    messagebox.showinfo("Success", "Category deleted!")
                    self.update_categories()
                except Exception as e:
                    messagebox.showerror("Error", str(e))
        
        def search_file(self):
            dialog = tk.Toplevel(self.root)
            dialog.title("Search File")
            dialog.geometry("300x100")
            
            ttk.Label(dialog, text="File name:").pack(pady=5)
            search_entry = ttk.Entry(dialog, width=30)
            search_entry.pack(pady=5)
            
            def search():
                try:
                    if not self.folder_path:
                        messagebox.showerror("Error", "Select a folder first")
                        return
                    
                    fname = search_entry.get().lower()
                    if not fname:
                        messagebox.showerror("Error", "Enter file name")
                        return
                    
                    results = []
                    for root, dirs, files in os.walk(self.folder_path):
                        for f in files:
                            if fname in f.lower():
                                results.append(os.path.join(root, f))
                    
                    if results:
                        messagebox.showinfo("Found", "\n".join(results))
                    else:
                        messagebox.showinfo("Not Found", "No files found")
                    dialog.destroy()
                except Exception as e:
                    messagebox.showerror("Error", str(e))
            
            ttk.Button(dialog, text="Search", command=search).pack(pady=10)
        
        def rename_file(self):
            selected = self.files_tree.selection()
            if not selected:
                messagebox.showerror("Error", "Select a file to rename")
                return
            
            old_name = self.files_tree.item(selected[0])["text"]
            
            dialog = tk.Toplevel(self.root)
            dialog.title("Rename File")
            dialog.geometry("300x100")
            
            ttk.Label(dialog, text="New name:").pack(pady=5)
            name_entry = ttk.Entry(dialog, width=30)
            name_entry.insert(0, old_name)
            name_entry.pack(pady=5)
            
            def rename():
                new_name = name_entry.get().strip()
                if not new_name:
                    messagebox.showerror("Error", "Name cannot be empty")
                    return
                
                old_path = os.path.join(self.folder_path, old_name)
                new_path = os.path.join(self.folder_path, new_name)
                
                # Handle duplicates
                original_new_path = new_path
                if os.path.exists(new_path) and new_path != old_path:
                    new_path = handle_duplicate(new_path)
                    messagebox.showinfo("Info", f"File renamed with duplicate handling: {os.path.basename(new_path)}")
                
                try:
                    os.rename(old_path, new_path)
                    undo_system.add_operation('rename', old_path, new_path, original_new_path)
                    log(f"Renamed {old_name} to {new_name}")
                    messagebox.showinfo("Success", "File renamed!")
                    self.update_files()
                    self.update_undo_buttons()
                    dialog.destroy()
                except Exception as e:
                    messagebox.showerror("Error", str(e))
            
            ttk.Button(dialog, text="Rename", command=rename).pack(pady=10)
        
        def undo_action(self):
            """Undo the last operation"""
            operation = undo_system.undo()
            
            if not operation:
                messagebox.showinfo("Undo", "Nothing to undo")
                return
            
            try:
                op_type = operation['type']
                source = operation['source']
                destination = operation['destination']
                
                if op_type == 'organize':
                    # Undo file organization (move back)
                    if os.path.exists(source):
                        shutil.move(source, destination)
                        undo_system.add_to_redo(operation)
                        log("Undo: Moved file back to original location")
                
                elif op_type == 'restore':
                    # Undo restore (move back to category)
                    if os.path.exists(source):
                        shutil.move(source, destination)
                        undo_system.add_to_redo(operation)
                        log("Undo: Restored file to category folder")
                
                elif op_type == 'add':
                    # Undo add (delete the added file)
                    if os.path.exists(destination):
                        os.remove(destination)
                        undo_system.add_to_redo(operation)
                        log("Undo: Removed added file")
                
                elif op_type == 'delete':
                    # Undo delete (restore from backup)
                    backup = source
                    original = destination
                    if os.path.exists(backup):
                        shutil.move(backup, original)
                        undo_system.add_to_redo(operation)
                        log("Undo: Restored deleted file")
                
                elif op_type == 'rename':
                    # Undo rename
                    if os.path.exists(destination):
                        os.rename(destination, source)
                        undo_system.add_to_redo(operation)
                        log("Undo: Reverted file rename")
                
                messagebox.showinfo("Success", "Undo completed!")
                self.refresh_display()
                self.update_undo_buttons()
                
            except Exception as e:
                messagebox.showerror("Error", f"Undo failed: {str(e)}")
        
        def redo_action(self):
            """Redo the last undone operation"""
            operation = undo_system.redo()
            
            if not operation:
                messagebox.showinfo("Redo", "Nothing to redo")
                return
            
            try:
                op_type = operation['type']
                source = operation['source']
                destination = operation['destination']
                
                if op_type == 'organize':
                    # Redo organize
                    if os.path.exists(source):
                        shutil.move(source, destination)
                        undo_system.undo_stack.append(operation)
                        log("Redo: Organized file again")
                
                elif op_type == 'restore':
                    # Redo restore
                    if os.path.exists(source):
                        shutil.move(source, destination)
                        undo_system.undo_stack.append(operation)
                        log("Redo: Restored file again")
                
                elif op_type == 'add':
                    # Redo add
                    if os.path.exists(source):
                        shutil.copy2(source, destination)
                        undo_system.undo_stack.append(operation)
                        log("Redo: Added file again")
                
                elif op_type == 'delete':
                    # Redo delete
                    if os.path.exists(destination):
                        os.remove(destination)
                        undo_system.undo_stack.append(operation)
                        log("Redo: Deleted file again")
                
                elif op_type == 'rename':
                    # Redo rename
                    if os.path.exists(source):
                        os.rename(source, destination)
                        undo_system.undo_stack.append(operation)
                        log("Redo: Renamed file again")
                
                messagebox.showinfo("Success", "Redo completed!")
                self.refresh_display()
                self.update_undo_buttons()
                
            except Exception as e:
                messagebox.showerror("Error", f"Redo failed: {str(e)}")
        
        def clear_undo_history(self):
            """Clear the undo/redo history"""
            if messagebox.askyesno("Confirm", "Clear all undo/redo history?"):
                undo_system.clear()
                self.update_undo_buttons()
                messagebox.showinfo("Success", "History cleared!")

if __name__ == "__main__":
    root = tk.Tk()
    app = FileOrganizerGUI(root)
    root.mainloop()