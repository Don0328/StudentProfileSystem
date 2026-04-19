# main.py
# HOW TO RUN: python main.py
# INSTALL FIRST: pip install matplotlib numpy

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

def ensure_data_files():
    data_dir = os.path.join(os.path.dirname(__file__), "data")
    os.makedirs(data_dir, exist_ok=True)
    for filename in ["users.txt", "passwords.txt", "grades.txt", "eca.txt"]:
        path = os.path.join(data_dir, filename)
        if not os.path.exists(path):
            open(path, "w").close()

if __name__ == "__main__":
    ensure_data_files()
    from gui_login import launch_login
    launch_login()