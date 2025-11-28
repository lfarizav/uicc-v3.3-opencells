#!/bin/bash
# Launcher for UICC Programmer GUI

# Check if Python3 is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python3 is not installed"
    echo "Please install it: sudo apt-get install python3 python3-tk"
    exit 1
fi

# Check if tkinter is available
python3 -c "import tkinter" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Error: Python tkinter is not installed"
    echo "Please install it: sudo apt-get install python3-tk"
    exit 1
fi

# Check if program_uicc_pcsc exists
if [ ! -f "./program_uicc_pcsc" ]; then
    echo "Error: program_uicc_pcsc not found"
    echo "Please run 'make' first to build the programs"
    exit 1
fi

# Launch the GUI
echo "Starting UICC Programmer GUI..."
python3 uicc_gui.py
