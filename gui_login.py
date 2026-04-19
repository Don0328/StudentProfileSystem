# gui_login.py
# This is the first window the user sees — the Login Screen
# Uses tkinter which comes built-in with Python (no install needed)

import tkinter as tk
from tkinter import messagebox
from auth import authenticate   # Our login checker


def launch_login():

    # Create the main window
    root = tk.Tk()
    root.title("Student Profile System - Login")
    root.geometry("450x500")      # Width x Height in pixels
    root.resizable(False, False)  # Prevent resizing
    root.configure(bg="#1E2A3A")  # Dark background color

    # Track how many times login has failed
    failed_attempts = [0]   # Using a list so the inner function can change it

    # ── TOP BANNER ────────────────────────────────────────────
    banner = tk.Frame(root, bg="#2C3E50", pady=20)
    banner.pack(fill="x")   # fill="x" means stretch across full width

    tk.Label(banner,
             text="🎓",
             font=("Arial", 36),
             bg="#2C3E50").pack()

    tk.Label(banner,
             text="Student Profile System",
             font=("Arial", 16, "bold"),
             fg="white",
             bg="#2C3E50").pack()

    tk.Label(banner,
             text="Fundamentals of Data Science  |  2025/2026",
             font=("Arial", 9),
             fg="#95A5A6",
             bg="#2C3E50").pack(pady=(3, 0))

    # ── LOGIN FORM ────────────────────────────────────────────
    form = tk.Frame(root, bg="#1E2A3A", padx=50, pady=30)
    form.pack(fill="both", expand=True)

    # Username label and input box
    tk.Label(form,
             text="Username",
             font=("Arial", 11, "bold"),
             fg="#BDC3C7",
             bg="#1E2A3A",
             anchor="w").pack(fill="x", pady=(10, 3))

    entry_username = tk.Entry(form,
                              font=("Arial", 12),
                              bg="#2C3E50",
                              fg="white",
                              insertbackground="white",   # Cursor color
                              relief="flat",
                              highlightthickness=2,
                              highlightbackground="#3D4F60",
                              highlightcolor="#4A90D9")
    entry_username.pack(fill="x", ipady=8)

    # Password label and input box
    tk.Label(form,
             text="Password",
             font=("Arial", 11, "bold"),
             fg="#BDC3C7",
             bg="#1E2A3A",
             anchor="w").pack(fill="x", pady=(15, 3))

    entry_password = tk.Entry(form,
                              font=("Arial", 12),
                              bg="#2C3E50",
                              fg="white",
                              insertbackground="white",
                              show="●",                  # Hide password with dots
                              relief="flat",
                              highlightthickness=2,
                              highlightbackground="#3D4F60",
                              highlightcolor="#4A90D9")
    entry_password.pack(fill="x", ipady=8)

    # Label to show error messages (empty by default)
    error_var = tk.StringVar()
    error_var.set("")
    tk.Label(form,
             textvariable=error_var,
             font=("Arial", 10),
             fg="#E74C3C",
             bg="#1E2A3A").pack(pady=(10, 0))

    # ── LOGIN BUTTON ──────────────────────────────────────────
    def on_login_click():
        # This function runs when the Login button is clicked

        username = entry_username.get().strip()   # Get text and remove spaces
        password = entry_password.get().strip()

        # Check if fields are empty
        if username == "" or password == "":
            error_var.set("Please enter both username and password.")
            return

        # Call authenticate() from auth.py
        success, result = authenticate(username, password)

        if success == True:
            # Login worked! Close this window and open the right dashboard
            user = result
            root.destroy()   # Close login window

            if user.role == "admin":
                from gui_admin import launch_admin_dashboard
                launch_admin_dashboard(user)
            else:
                from gui_student import launch_student_dashboard
                launch_student_dashboard(user)

        else:
            # Login failed — show error and count the attempt
            failed_attempts[0] = failed_attempts[0] + 1
            error_var.set(result + "  (Attempt " + str(failed_attempts[0]) + ")")

            # Lock after 5 wrong attempts
            if failed_attempts[0] >= 5:
                messagebox.showerror("Locked Out",
                    "Too many failed attempts.\nThe app will now close.")
                root.destroy()

    tk.Button(form,
              text="LOGIN",
              command=on_login_click,
              font=("Arial", 12, "bold"),
              bg="#4A90D9",
              fg="white",
              activebackground="#357ABD",
              activeforeground="white",
              relief="flat",
              cursor="hand2",   # Hand cursor on hover
              pady=10).pack(fill="x", pady=(20, 0))

    # Pressing Enter key also triggers login
    root.bind("<Return>", lambda event: on_login_click())

    # Small hint at the bottom (remove before real submission if needed)
    tk.Label(root,
             text="admin/admin123  |  bibhuti/bibhuti123  |  prince/prince123  |  suresh/suresh123",
             font=("Arial", 7),
             fg="#566573",
             bg="#1E2A3A").pack(pady=(0, 12))

    root.mainloop()   # Keep the window open and running