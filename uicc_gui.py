#!/usr/bin/env python3
"""
UICC/SIM Card Programming GUI
A user-friendly graphical interface for programming USIM/SIM cards
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import subprocess
import threading
import os
import re

class UICCProgrammerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("USIM/SIM Card Programmer")
        self.root.geometry("900x700")
        
        # Variables
        self.use_pcsc = tk.BooleanVar(value=True)
        self.port = tk.StringVar(value="auto")
        self.adm = tk.StringVar()
        self.iccid = tk.StringVar()
        self.imsi = tk.StringVar()
        self.opc = tk.StringVar()
        self.op = tk.StringVar()
        self.isdn = tk.StringVar()
        self.acc = tk.StringVar()
        self.key = tk.StringVar()
        self.mnc_size = tk.StringVar(value="2")
        self.spn = tk.StringVar(value="open cells")
        self.act = tk.StringVar(value="7c00")
        self.use_op = tk.BooleanVar(value=False)
        self.authenticate = tk.BooleanVar(value=False)
        self.no_read_after = tk.BooleanVar(value=False)
        
        self.create_widgets()
        self.check_card_on_startup()
        
    def create_widgets(self):
        # Create notebook for tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Tab 1: Card Reader & Information
        tab1 = ttk.Frame(notebook)
        notebook.add(tab1, text="Card Reader & Info")
        self.create_reader_tab(tab1)
        
        # Tab 2: Programming
        tab2 = ttk.Frame(notebook)
        notebook.add(tab2, text="Program Card")
        self.create_programming_tab(tab2)
        
        # Tab 3: Advanced
        tab3 = ttk.Frame(notebook)
        notebook.add(tab3, text="Advanced")
        self.create_advanced_tab(tab3)
        
        # Output console at the bottom
        console_frame = ttk.LabelFrame(self.root, text="Console Output")
        console_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.console = scrolledtext.ScrolledText(console_frame, height=10, bg='black', fg='green')
        self.console.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
    def create_reader_tab(self, parent):
        # Card reader selection
        reader_frame = ttk.LabelFrame(parent, text="Card Reader")
        reader_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Radiobutton(reader_frame, text="USB PC/SC Reader (auto-detect)", 
                       variable=self.use_pcsc, value=True).grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        ttk.Radiobutton(reader_frame, text="Serial Reader", 
                       variable=self.use_pcsc, value=False).grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        
        ttk.Label(reader_frame, text="Port (leave 'auto' for USB):").grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
        ttk.Entry(reader_frame, textvariable=self.port, width=30).grid(row=2, column=1, sticky=tk.W, padx=10, pady=5)
        
        # Buttons
        btn_frame = ttk.Frame(reader_frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="Read Card Info", command=self.read_card).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Detect Reader", command=self.detect_reader).pack(side=tk.LEFT, padx=5)
        
        # Card information display
        info_frame = ttk.LabelFrame(parent, text="Current Card Information")
        info_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.info_text = scrolledtext.ScrolledText(info_frame, height=15, bg='white')
        self.info_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
    def create_programming_tab(self, parent):
        # Create scrollable frame
        canvas = tk.Canvas(parent)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Essential fields
        essential_frame = ttk.LabelFrame(scrollable_frame, text="Essential Settings (Required)")
        essential_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(essential_frame, text="ADM Code (8 digits):").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        ttk.Entry(essential_frame, textvariable=self.adm, width=40, show="*").grid(row=0, column=1, sticky=tk.W, padx=10, pady=5)
        ttk.Label(essential_frame, text="(Master password - required to program)").grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(essential_frame, text="IMSI:").grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        ttk.Entry(essential_frame, textvariable=self.imsi, width=40).grid(row=1, column=1, sticky=tk.W, padx=10, pady=5)
        ttk.Label(essential_frame, text="(15 digits - subscriber identity)").grid(row=1, column=2, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(essential_frame, text="Ki/Key:").grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
        ttk.Entry(essential_frame, textvariable=self.key, width=40).grid(row=2, column=1, sticky=tk.W, padx=10, pady=5)
        ttk.Label(essential_frame, text="(32 hex digits - authentication key)").grid(row=2, column=2, sticky=tk.W, padx=5, pady=5)
        
        # OP/OPc selection
        op_frame = ttk.Frame(essential_frame)
        op_frame.grid(row=3, column=0, columnspan=3, sticky=tk.W, padx=10, pady=5)
        
        ttk.Checkbutton(op_frame, text="Use OP instead of OPc", variable=self.use_op).pack(side=tk.LEFT)
        
        ttk.Label(essential_frame, text="OPc:").grid(row=4, column=0, sticky=tk.W, padx=10, pady=5)
        self.opc_entry = ttk.Entry(essential_frame, textvariable=self.opc, width=40)
        self.opc_entry.grid(row=4, column=1, sticky=tk.W, padx=10, pady=5)
        ttk.Label(essential_frame, text="(32 hex digits - operator code)").grid(row=4, column=2, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(essential_frame, text="OP:").grid(row=5, column=0, sticky=tk.W, padx=10, pady=5)
        self.op_entry = ttk.Entry(essential_frame, textvariable=self.op, width=40, state='disabled')
        self.op_entry.grid(row=5, column=1, sticky=tk.W, padx=10, pady=5)
        ttk.Label(essential_frame, text="(Alternative to OPc)").grid(row=5, column=2, sticky=tk.W, padx=5, pady=5)
        
        self.use_op.trace('w', self.toggle_op_opc)
        
        # Optional fields
        optional_frame = ttk.LabelFrame(scrollable_frame, text="Optional Settings")
        optional_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(optional_frame, text="ICCID:").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        ttk.Entry(optional_frame, textvariable=self.iccid, width=40).grid(row=0, column=1, sticky=tk.W, padx=10, pady=5)
        ttk.Label(optional_frame, text="(Card ID)").grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(optional_frame, text="MSISDN/Phone:").grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        ttk.Entry(optional_frame, textvariable=self.isdn, width=40).grid(row=1, column=1, sticky=tk.W, padx=10, pady=5)
        ttk.Label(optional_frame, text="(Phone number)").grid(row=1, column=2, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(optional_frame, text="Service Provider Name:").grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
        ttk.Entry(optional_frame, textvariable=self.spn, width=40).grid(row=2, column=1, sticky=tk.W, padx=10, pady=5)
        ttk.Label(optional_frame, text="(Network name shown on phone)").grid(row=2, column=2, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(optional_frame, text="MNC Size:").grid(row=3, column=0, sticky=tk.W, padx=10, pady=5)
        ttk.Spinbox(optional_frame, from_=2, to=3, textvariable=self.mnc_size, width=10).grid(row=3, column=1, sticky=tk.W, padx=10, pady=5)
        ttk.Label(optional_frame, text="(2 or 3 digits)").grid(row=3, column=2, sticky=tk.W, padx=5, pady=5)
        
        # Program button
        btn_frame = ttk.Frame(scrollable_frame)
        btn_frame.pack(fill=tk.X, padx=10, pady=20)
        
        ttk.Button(btn_frame, text="Program Card", command=self.program_card, 
                  style='Accent.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Clear All Fields", command=self.clear_fields).pack(side=tk.LEFT, padx=5)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
    def create_advanced_tab(self, parent):
        adv_frame = ttk.LabelFrame(parent, text="Advanced Options")
        adv_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(adv_frame, text="ACC (Access Control):").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        ttk.Entry(adv_frame, textvariable=self.acc, width=40).grid(row=0, column=1, sticky=tk.W, padx=10, pady=5)
        
        ttk.Label(adv_frame, text="ACT (Technology bitmap):").grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        ttk.Entry(adv_frame, textvariable=self.act, width=40).grid(row=1, column=1, sticky=tk.W, padx=10, pady=5)
        
        ttk.Checkbutton(adv_frame, text="Test Authentication (Milenage)", 
                       variable=self.authenticate).grid(row=2, column=0, columnspan=2, sticky=tk.W, padx=10, pady=5)
        
        ttk.Checkbutton(adv_frame, text="Don't read after write", 
                       variable=self.no_read_after).grid(row=3, column=0, columnspan=2, sticky=tk.W, padx=10, pady=5)
        
        # About section
        about_frame = ttk.LabelFrame(parent, text="About")
        about_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        about_text = """
USIM/SIM Card Programmer GUI
Version 1.0

A user-friendly interface for programming USIM/SIM cards
Based on the UICC programming tools by Laurent THOMAS, Open Cells Project

Features:
• Auto-detect USB PC/SC card readers
• Support for serial card readers
• Easy-to-use interface for all programming options
• Real-time console output

Requirements:
• Card reader (USB PC/SC or Serial)
• ADM code (8 digits) - the card's master password
• Root/sudo privileges to access hardware

Note: Always ensure you have the correct ADM code before programming.
Incorrect programming can make the card unusable.
        """
        
        about_label = tk.Label(about_frame, text=about_text, justify=tk.LEFT, bg='white')
        about_label.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
    def toggle_op_opc(self, *args):
        if self.use_op.get():
            self.opc_entry.config(state='disabled')
            self.op_entry.config(state='normal')
        else:
            self.opc_entry.config(state='normal')
            self.op_entry.config(state='disabled')
            
    def log(self, message, color='green'):
        self.console.insert(tk.END, message + "\n")
        self.console.see(tk.END)
        self.root.update()
        
    def run_command(self, command, show_output=True):
        """Run a shell command and return output"""
        try:
            self.log(f"$ {command}", 'yellow')
            process = subprocess.Popen(
                command,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True
            )
            
            output = []
            for line in iter(process.stdout.readline, ''):
                if line:
                    if show_output:
                        self.log(line.rstrip())
                    output.append(line)
            
            process.wait()
            return ''.join(output), process.returncode
        except Exception as e:
            self.log(f"Error: {str(e)}", 'red')
            return str(e), 1
            
    def check_card_on_startup(self):
        """Check if card reader is available on startup"""
        self.log("Checking for card reader...")
        if os.path.exists('./program_uicc_pcsc'):
            self.log("UICC programmer found. Ready to use.")
        else:
            self.log("Warning: program_uicc_pcsc not found. Please run 'make' first.", 'orange')
            
    def detect_reader(self):
        """Detect available card readers"""
        self.console.delete(1.0, tk.END)
        self.log("Detecting card readers...")
        
        # Check USB readers
        output, _ = self.run_command("lsusb | grep -i 'smart\\|card\\|ccid'", show_output=False)
        if output:
            self.log("\nUSB Card Readers found:")
            self.log(output)
        else:
            self.log("No USB card readers detected")
            
        # Check serial ports
        output, _ = self.run_command("ls /dev/ttyUSB* 2>/dev/null", show_output=False)
        if output:
            self.log("\nSerial ports found:")
            self.log(output)
        else:
            self.log("No serial ports detected")
            
    def read_card(self):
        """Read card information"""
        self.console.delete(1.0, tk.END)
        self.info_text.delete(1.0, tk.END)
        
        # Stop pcscd if using PCSC
        if self.use_pcsc.get():
            self.log("Stopping pcscd service...")
            self.run_command("sudo systemctl stop pcscd.socket pcscd.service 2>/dev/null", show_output=False)
        
        # Build command
        if self.use_pcsc.get():
            cmd = "sudo ./program_uicc_pcsc"
            if self.port.get() != "auto":
                cmd += f" --port {self.port.get()}"
        else:
            port_val = self.port.get() if self.port.get() != "auto" else "/dev/ttyUSB0"
            cmd = f"sudo ./program_uicc --port {port_val}"
        
        self.log("Reading card information...")
        output, retcode = self.run_command(cmd)
        
        # Display in info box
        self.info_text.insert(tk.END, output)
        
        if retcode == 0:
            self.log("\n✓ Card read successfully")
        else:
            self.log("\n✗ Failed to read card", 'red')
            messagebox.showerror("Error", "Failed to read card. Check console for details.")
            
    def program_card(self):
        """Program the card with specified values"""
        # Validate required fields
        if not self.adm.get() or len(self.adm.get()) != 8:
            messagebox.showerror("Validation Error", "ADM code must be exactly 8 digits")
            return
            
        if not self.imsi.get():
            messagebox.showerror("Validation Error", "IMSI is required")
            return
            
        if not self.key.get():
            messagebox.showerror("Validation Error", "Ki/Key is required")
            return
            
        if not self.use_op.get() and not self.opc.get():
            messagebox.showerror("Validation Error", "Either OPc or OP is required")
            return
            
        # Confirm
        if not messagebox.askyesno("Confirm", "Are you sure you want to program the card?\n\nThis will modify the card permanently!"):
            return
            
        self.console.delete(1.0, tk.END)
        
        # Stop pcscd if using PCSC
        if self.use_pcsc.get():
            self.log("Stopping pcscd service...")
            self.run_command("sudo systemctl stop pcscd.socket pcscd.service 2>/dev/null", show_output=False)
        
        # Build command
        if self.use_pcsc.get():
            cmd = "sudo ./program_uicc_pcsc"
            if self.port.get() != "auto":
                cmd += f" --port {self.port.get()}"
        else:
            port_val = self.port.get() if self.port.get() != "auto" else "/dev/ttyUSB0"
            cmd = f"sudo ./program_uicc --port {port_val}"
        
        # Add parameters
        cmd += f" --adm {self.adm.get()}"
        cmd += f" --imsi {self.imsi.get()}"
        cmd += f" --key {self.key.get()}"
        
        if self.use_op.get() and self.op.get():
            cmd += f" --xx {self.op.get()}"
        elif self.opc.get():
            cmd += f" --opc {self.opc.get()}"
            
        if self.iccid.get():
            cmd += f" --iccid {self.iccid.get()}"
        if self.isdn.get():
            cmd += f" --isdn {self.isdn.get()}"
        if self.spn.get():
            cmd += f' --spn "{self.spn.get()}"'
        if self.mnc_size.get():
            cmd += f" --MNCsize {self.mnc_size.get()}"
        if self.acc.get():
            cmd += f" --acc {self.acc.get()}"
        if self.act.get():
            cmd += f" --act {self.act.get()}"
        if self.authenticate.get():
            cmd += " --authenticate"
        if self.no_read_after.get():
            cmd += " --noreadafter"
        
        self.log("Programming card...")
        self.log("Command: " + cmd)
        
        output, retcode = self.run_command(cmd)
        
        if retcode == 0:
            self.log("\n✓ Card programmed successfully!")
            messagebox.showinfo("Success", "Card programmed successfully!")
        else:
            self.log("\n✗ Programming failed", 'red')
            messagebox.showerror("Error", "Programming failed. Check console for details.")
            
    def clear_fields(self):
        """Clear all input fields"""
        if messagebox.askyesno("Confirm", "Clear all fields?"):
            self.adm.set("")
            self.iccid.set("")
            self.imsi.set("")
            self.opc.set("")
            self.op.set("")
            self.isdn.set("")
            self.acc.set("")
            self.key.set("")
            self.mnc_size.set("2")
            self.spn.set("open cells")
            self.act.set("7c00")
            self.authenticate.set(False)
            self.no_read_after.set(False)

def main():
    root = tk.Tk()
    
    # Set theme (try to use better looking theme if available)
    style = ttk.Style()
    available_themes = style.theme_names()
    if 'clam' in available_themes:
        style.theme_use('clam')
    
    app = UICCProgrammerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
