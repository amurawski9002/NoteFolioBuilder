import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
import os
import struct
import re
from pathlib import Path

class NoteFolioBuilderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("NoteFolio Builder for TI-89 Titanium")
        self.root.geometry("600x750")
        self.root.minsize(600, 700)

        # State variables
        self.template_path = None
        self.template_bytes = None
        self.txt_file_path = None
        
        # UI Variables
        self.template_label_var = tk.StringVar(value="No template loaded")
        self.var_name_var = tk.StringVar()
        self.folder_name_var = tk.StringVar()
        self.output_filename_var = tk.StringVar()
        self.log_text = []

        self._setup_ui()
        self._discover_template()

    def _setup_ui(self):
        """Constructs the GUI layout."""
        main_frame = tk.Frame(self.root, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 1. Template Status Bar Section
        tk.Label(main_frame, text="1. Template File", font=("Arial", 10, "bold")).pack(anchor="w")
        template_frame = tk.Frame(main_frame, pady=5)
        template_frame.pack(fill="x")
        
        tk.Label(template_frame, textvariable=self.template_label_var, 
                 fg="blue", wraplength=450, justify="left").pack(side="left", expand=True, fill="x")
        tk.Button(template_frame, text="Browse Template...", command=self._browse_template).pack(side="right")

        ttk.Separator(main_frame, orient="horizontal").pack(fill="x", pady=10)

        # 2. Upload .txt File Section
        tk.Label(main_frame, text="2. Upload .txt File (Note Content)", font=("Arial", 10, "bold")).pack(anchor="w")
        txt_frame = tk.Frame(main_frame, pady=5)
        txt_frame.pack(fill="both", expand=True)

        tk.Button(txt_frame, text="Browse .txt File...", command=self._browse_txt).pack(anchor="w", pady=5)
        
        self.text_editor = scrolledtext.ScrolledText(txt_frame, height=10, font=("Consolas", 10))
        self.text_editor.pack(fill="both", expand=True)

        ttk.Separator(main_frame, orient="horizontal").pack(fill="x", pady=10)

        # 3. Calculator Settings Section
        tk.Label(main_frame, text="3. Calculator Settings", font=("Arial", 10, "bold")).pack(anchor="w")
        settings_frame = tk.Frame(main_frame, pady=5)
        settings_frame.pack(fill="x")

        # Var Name
        tk.Label(settings_frame, text="Variable Name (max 8, lowercase):").grid(row=0, column=0, sticky="w", pady=2)
        tk.Entry(settings_frame, textvariable=self.var_name_var).grid(row=0, column=1, sticky="ew", padx=5)
        
        # Folder Name
        tk.Label(settings_frame, text="Folder Name (max 8):").grid(row=1, column=0, sticky="w", pady=2)
        tk.Entry(settings_frame, textvariable=self.folder_name_var).grid(row=1, column=1, sticky="ew", padx=5)

        # Output Filename
        tk.Label(settings_frame, text="Output Filename:").grid(row=2, column=0, sticky="w", pady=2)
        tk.Entry(settings_frame, textvariable=self.output_filename_var).grid(row=2, column=1, sticky="ew", padx=5)
        
        settings_frame.columnconfigure(1, weight=1)

        ttk.Separator(main_frame, orient="horizontal").pack(fill="x", pady=10)

        # 4. Build & Status Section
        tk.Button(main_frame, text="GENERATE .89y FILE", bg="#2ecc71", fg="white", 
                  font=("Arial", 12, "bold"), height=2, command=self._generate_file).pack(fill="x")

        tk.Label(main_frame, text="Status Log:", font=("Arial", 9, "italic")).pack(anchor="w", pady=(15, 0))
        self.status_log_widget = scrolledtext.ScrolledText(main_frame, height=6, state='disabled', 
                                                           bg="#f0f0f0", font=("Consolas", 9))
        self.status_log_widget.pack(fill="both", expand=True)

    # --- Logic Helpers ---

    def _log(self, message):
        """Updates the status log widget."""
        self.status_log_widget.config(state='normal')
        self.status_log_widget.insert(tk.END, f"> {message}\n")
        self.status_log_widget.see(tk.END)
        self.status_log_widget.config(state='disabled')
        self.log_text.append(message)

    def _discover_template(self):
        """Scans the script directory for a .89y template."""
        script_dir = Path(os.path.dirname(os.path.abspath(__file__)))
        templates = list(script_dir.glob("*.89y"))
        
        if templates:
            self._load_template(str(templates[0]))
        else:
            self._log("No template found in script directory.")

    def _browse_template(self):
        path = filedialog.askopenfilename(filetypes=[("TI-89 Template", "*.89y")])
        if path:
            self._load_template(path)

    def _load_template(self, path):
        """Validates and loads the template file."""
        try:
            with open(path, "rb") as f:
                data = f.read()

            # Validation
            if len(data) < 84:
                raise ValueError("Template file too small (< 84 bytes).")
            if not data.startswith(b"**TI89**"):
                raise ValueError("Invalid template header. Must start with '**TI89**'.")
            if data[80:82] != b"\xA5\x5A":
                raise ValueError("Invalid template magic bytes at offset 80.")

            self.template_path = path
            self.template_bytes = data
            self.template_label_var.set(os.path.basename(path))
            
            # Extract folder name from template (Offset 10-18)
            folder_raw = data[10:18].decode("ascii", errors="replace").rstrip('\x00')
            self.folder_name_var.set(folder_raw[:8])
            
            self._log(f"Loaded template: {os.path.basename(path)}")
            self._log("Template validation successful.")

            # Prepare default variable name
            self.var_name_var.set("notes")
            
        except Exception as e:
            self.template_label_var.set("ERROR LOADING TEMPLATE")
            messagebox.showerror("Template Error", str(e))
            self._log(f"Error: {str(e)}")

    def _browse_txt(self):
        path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt")])
        if path:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()
                self.text_editor.delete("1.0", tk.END)
                self.text_editor.insert(tk.END, content)
                self.txt_file_path = path
                
                # Set default variable name to txt filename stem
                stem = Path(path).stem.lower()
                # Enforce TI rules: lowercase/digits, max 8
                stem = re.sub(r'[^a-z0-9]', '', stem)[:8]
                if stem and not stem[0].isalpha():
                    stem = "v_" + stem[:6]
                self.var_name_var.set(stem)
                
                # Update output filename default
                folder = self.folder_name_var.get()
                self.output_filename_var.set(f"{folder}.{stem}.89y")
                
                self._log(f"Loaded text file: {os.path.basename(path)}")
            except Exception as e:
                messagebox.showerror("File Error", f"Could not read text file: {e}")

    def _generate_file(self):
        """The core binary construction logic."""
        if not self.template_bytes:
            messagebox.showerror("Error", "No valid template loaded.")
            return

        try:
            # 1. Gather and Sanitize Inputs
            raw_text = self.text_editor.get("1.0", tk.END).strip()
            if not raw_text and self.txt_file_path:
                 with open(self.txt_file_path, "r", encoding="utf-8") as f:
                    raw_text = f.read().strip()

            normalized = raw_text.replace('\r\n', '\n').replace('\r', '\n')
            if not normalized.endswith('\n'):
                normalized += '\n'
            
            note_payload_str = normalized.replace('\n', '\r')
            ascii_bytes = note_payload_str.encode("ascii", errors="replace")

            # 2. Build Inner FLIO Data Block
            inner = bytearray()
            inner += b"\x00\x00\x00\x01" # Version 1
            inner += ascii_bytes
            inner += b"\x00\x00\x46\x4C\x49\x4F\x00\xF8" # End signature

            if len(inner) > 65000:
                raise ValueError(f"Note size ({len(inner)} bytes) exceeds TI-89 RAM limit (65000).")

            # 3. Build Data Block (Length + Inner + Checksum)
            data_block = bytearray()
            data_block += struct.pack(">I", len(inner)) # 4-byte big-endian len
            data_block += inner
            
            checksum = sum(data_block) & 0xFFFF
            data_block += struct.pack("<H", checksum)

            # 4. Prepare Header
            header = bytearray(self.template_bytes[:84])

            # Sanitize and write Folder Name (Offset 10-18, 8 bytes)
            folder_val = self.folder_name_var.get().strip()
            folder_bytes = folder_val.encode("ascii").ljust(8, b"\x00")[:8]
            header[10:18] = folder_bytes

            # Sanitize and write Variable Name (Offset 64-72, 8 bytes)
            var_val = self.var_name_var.get().strip().lower()
            if not re.match(r'^[a-z][a-z0-9]*$', var_val):
                raise ValueError("Variable name must be lowercase, start with a letter, and contain only alphanumeric chars.")
            if len(var_val) > 8:
                var_val = var_val[:8]
            
            var_bytes = var_val.encode("ascii").ljust(8, b"\x00")[:8]
            header[64:72] = var_bytes

            # Update total file size (Offset 76-80, 4 bytes little-endian)
            total_file_bytes = 84 + len(data_block)
            header[76:80] = struct.pack("<I", total_file_bytes)

            # 5. Final Assembly and Verification
            final_file_data = header + data_block

            assert len(header) == 84
            assert header[80:82] == b"\xA5\x5A"
            assert header[82:84] == b"\x00\x00"
            assert len(final_file_data) == total_file_bytes

            # 6. Write to File
            output_name = self.output_filename_var.get()
            if not output_name.lower().endswith(".89y"):
                output_name += ".89y"
            
            output_path = os.path.join(os.path.dirname(self.template_path), output_name)
            
            with open(output_path, "wb") as f:
                f.write(final_file_data)

            self._log("--- SUCCESS ---")
            self._log(f"File: {output_name}")
            self._log(f"Size: {len(final_file_data)} bytes")
            self._log("REMINDER: Delete existing variable on calculator before sending.")
            messagebox.showinfo("Build Complete", f"Generated: {output_name}\nSize: {len(final_file_data)} bytes\n\nDon't forget to delete the old variable on the TI device first!")

        except Exception as e:
            self._log(f"BUILD FAILED: {str(e)}")
            messagebox.showerror("Build Error", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = NoteFolioBuilderApp(root)
    root.mainloop()