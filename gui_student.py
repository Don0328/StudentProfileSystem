# gui_student.py
# The Student Dashboard — what a student sees after logging in
# Student can: view profile, grades, ECA, and update their own profile

import tkinter as tk
from tkinter import messagebox
from file_handler import (load_grades_for, load_eca_for,
                           update_user_profile, save_eca, load_all_users)
from analytics import plot_subject_radar

BG_DARK  = "#1E2A3A"
BG_PANEL = "#2C3E50"
BG_CARD  = "#243342"
ACCENT   = "#2ECC71"   # Green theme for students
RED      = "#E74C3C"
WHITE    = "#FFFFFF"
GREY     = "#BDC3C7"


def launch_student_dashboard(student_user):

    root = tk.Tk()
    root.title("Student Dashboard — " + student_user.name)
    root.geometry("850x580")
    root.configure(bg=BG_DARK)

    # ── LEFT SIDEBAR ──────────────────────────────────────────
    sidebar = tk.Frame(root, bg=BG_PANEL, width=210)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    tk.Label(sidebar, text="🎓",
             font=("Arial", 30), bg=BG_PANEL).pack(pady=(25, 5))

    tk.Label(sidebar, text=student_user.name,
             font=("Arial", 13, "bold"),
             fg=WHITE, bg=BG_PANEL).pack()

    tk.Label(sidebar, text="ID: " + student_user.user_id,
             font=("Arial", 9), fg=GREY, bg=BG_PANEL).pack()

    tk.Frame(sidebar, bg="#3D4F60", height=1).pack(
        fill="x", padx=15, pady=15)

    # ── RIGHT CONTENT AREA ────────────────────────────────────
    main_frame = tk.Frame(root, bg=BG_DARK)
    main_frame.pack(side="right", fill="both", expand=True, padx=20, pady=20)

    content = tk.Frame(main_frame, bg=BG_DARK)
    content.pack(fill="both", expand=True)

    def clear_content():
        for widget in content.winfo_children():
            widget.destroy()

    def page_title(text):
        tk.Label(content, text=text,
                 font=("Arial", 16, "bold"),
                 fg=WHITE, bg=BG_DARK,
                 anchor="w").pack(fill="x", pady=(0, 15))

    def info_card(label, value, value_color=WHITE):
        # A card-style info display box
        card = tk.Frame(content, bg=BG_CARD,
                        padx=15, pady=10,
                        highlightthickness=1,
                        highlightbackground="#3D4F60")
        card.pack(fill="x", pady=4)
        tk.Label(card, text=label,
                 font=("Arial", 9), fg=GREY, bg=BG_CARD).pack(anchor="w")
        tk.Label(card, text=value,
                 font=("Arial", 12, "bold"),
                 fg=value_color, bg=BG_CARD).pack(anchor="w")

    # ── PAGE: MY PROFILE ──────────────────────────────────────
    def show_profile():
        clear_content()
        page_title("👤 My Profile")

        # Reload fresh data from file (in case it was updated)
        all_users = load_all_users()
        user = all_users.get(student_user.username, student_user)

        info_card("Student ID",  user.user_id)
        info_card("Full Name",   user.name)
        info_card("Username",    user.username)
        info_card("Age",         str(user.age))
        info_card("Gender",      user.gender.capitalize())
        info_card("Role",        "Student", ACCENT)

    # ── PAGE: MY GRADES ───────────────────────────────────────
    def show_grades():
        clear_content()
        page_title("📚 My Grades")

        grades = load_grades_for(student_user.user_id)

        if len(grades) == 0:
            tk.Label(content, text="No grades found.",
                     fg=GREY, bg=BG_DARK,
                     font=("Arial", 12)).pack(pady=40)
            return

        # Draw a visual progress bar for each subject
        for subject in grades:
            mark = grades[subject]
            row  = tk.Frame(content, bg=BG_DARK)
            row.pack(fill="x", pady=5)

            # Subject label (left side)
            tk.Label(row, text=subject + ":",
                     font=("Arial", 11), fg=GREY, bg=BG_DARK,
                     width=12, anchor="w").pack(side="left")

            # Grey background bar
            bar_background = tk.Frame(row, bg="#3D4F60", height=22, width=300)
            bar_background.pack(side="left", padx=10)
            bar_background.pack_propagate(False)

            # Coloured fill bar (width = mark × 3, so 100 = 300px wide)
            if mark >= 65:
                bar_color = ACCENT   # Green if passing
            else:
                bar_color = RED      # Red if failing

            fill = tk.Frame(bar_background, bg=bar_color, height=22, width=mark * 3)
            fill.place(x=0, y=0)   # Place at the left edge of the background bar

            # Mark text (right side)
            tk.Label(row, text=str(mark) + "%",
                     font=("Arial", 11, "bold"),
                     fg=WHITE, bg=BG_DARK).pack(side="left")

        # Show average at the bottom
        total   = sum(grades.values())
        average = round(total / len(grades), 2)

        tk.Frame(content, bg="#3D4F60", height=1).pack(fill="x", pady=15)
        avg_color = ACCENT if average >= 65 else RED
        info_card("Overall Average", str(average) + "%", avg_color)

        # Button to show radar chart
        tk.Button(content,
                  text="  🕸  View My Radar Chart  ",
                  command=lambda: plot_subject_radar(student_user.user_id, student_user.name),
                  font=("Arial", 10, "bold"),
                  bg="#4A90D9", fg="white",
                  relief="flat", cursor="hand2",
                  padx=10, pady=8).pack(pady=15, anchor="w")

    # ── PAGE: ECA ACTIVITIES ──────────────────────────────────
    def show_eca():
        clear_content()
        page_title("🏆 My ECA Activities")

        eca = load_eca_for(student_user.user_id)

        if len(eca) == 0:
            tk.Label(content,
                     text="You are not enrolled in any ECA activities yet.",
                     fg=GREY, bg=BG_DARK,
                     font=("Arial", 12)).pack(pady=40)
            return

        # Show each activity as a card
        for i in range(len(eca)):
            activity = eca[i]
            card = tk.Frame(content, bg=BG_CARD,
                            padx=15, pady=12,
                            highlightthickness=1,
                            highlightbackground="#3D4F60")
            card.pack(fill="x", pady=4)
            tk.Label(card,
                     text=str(i + 1) + ".   " + activity,
                     font=("Arial", 12),
                     fg=WHITE, bg=BG_CARD).pack(anchor="w")

        tk.Frame(content, bg="#3D4F60", height=1).pack(fill="x", pady=15)
        info_card("Total Activities", str(len(eca)), ACCENT)

    # ── PAGE: UPDATE PROFILE ──────────────────────────────────
    def show_update_profile():
        clear_content()
        page_title("✏ Update My Profile")

        # Load current data
        all_users = load_all_users()
        user      = all_users.get(student_user.username, student_user)
        eca       = load_eca_for(user.user_id)

        def labeled_entry(label_text, default_value):
            tk.Label(content, text=label_text,
                     font=("Arial", 10), fg=GREY, bg=BG_DARK,
                     anchor="w").pack(fill="x", pady=(8, 2))
            e = tk.Entry(content,
                         font=("Arial", 10),
                         bg=BG_PANEL, fg=WHITE,
                         insertbackground="white",
                         relief="flat",
                         highlightthickness=1,
                         highlightcolor=ACCENT,
                         highlightbackground="#3D4F60")
            e.insert(0, default_value)
            e.pack(fill="x", ipady=6)
            return e

        f_name   = labeled_entry("Full Name:",           user.name)
        f_age    = labeled_entry("Age:",                  str(user.age))
        f_gender = labeled_entry("Gender (male/female):", user.gender)

        tk.Label(content, text="🏆 ECA Activities (comma-separated):",
                 font=("Arial", 10, "bold"), fg=ACCENT, bg=BG_DARK).pack(anchor="w", pady=(12, 4))

        f_eca = tk.Entry(content, font=("Arial", 10),
                          bg=BG_PANEL, fg=WHITE,
                          insertbackground="white",
                          relief="flat",
                          highlightthickness=1,
                          highlightcolor=ACCENT,
                          highlightbackground="#3D4F60")
        f_eca.insert(0, ", ".join(eca))
        f_eca.pack(fill="x", ipady=6, pady=4)

        def save_profile():
            new_name   = f_name.get().strip()
            new_gender = f_gender.get().strip().lower()
            age_text   = f_age.get().strip()

            if new_name == "":
                messagebox.showwarning("Missing", "Name cannot be empty.")
                return

            try:
                new_age = int(age_text)
            except:
                messagebox.showerror("Error", "Age must be a number.")
                return

            if new_gender != "male" and new_gender != "female":
                messagebox.showwarning("Invalid", "Gender must be 'male' or 'female'.")
                return

            new_eca = [a.strip() for a in f_eca.get().split(",") if a.strip() != ""]

            # Save to files
            update_user_profile(user.username, new_name, new_age, new_gender)
            save_eca(user.user_id, new_eca)

            # Update in-memory object so sidebar name could update
            student_user.name   = new_name
            student_user.age    = new_age
            student_user.gender = new_gender

            messagebox.showinfo("Updated", "Your profile has been updated successfully!")
            show_profile()   # Go back to profile view

        tk.Button(content,
                  text="  💾  Save Changes  ",
                  command=save_profile,
                  font=("Arial", 10, "bold"),
                  bg=ACCENT, fg="white",
                  relief="flat", cursor="hand2",
                  padx=8, pady=8).pack(pady=15, anchor="w")

    # ── SIDEBAR NAVIGATION ────────────────────────────────────
    nav_pages = [
        ("👤  My Profile",     show_profile),
        ("📚  My Grades",      show_grades),
        ("🏆  ECA Activities", show_eca),
        ("✏   Update Profile", show_update_profile),
    ]

    for label, command in nav_pages:
        tk.Button(sidebar,
                  text=label,
                  command=command,
                  font=("Arial", 11),
                  bg=BG_PANEL, fg=WHITE,
                  activebackground=ACCENT,
                  activeforeground="white",
                  relief="flat",
                  anchor="w",
                  cursor="hand2",
                  padx=20, pady=12).pack(fill="x")

    # Logout at the bottom of sidebar
    tk.Frame(sidebar, bg="#3D4F60", height=1).pack(
        fill="x", padx=15, side="bottom", pady=15)

    def logout():
        root.destroy()
        from gui_login import launch_login
        launch_login()

    tk.Button(sidebar,
              text="🚪  Logout",
              command=logout,
              font=("Arial", 10),
              bg=BG_PANEL, fg=RED,
              activebackground=RED,
              activeforeground="white",
              relief="flat", cursor="hand2",
              padx=20, pady=10).pack(side="bottom", fill="x")

    # Show profile as the default page
    show_profile()
    root.mainloop()