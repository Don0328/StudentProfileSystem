# gui_admin.py
# The Admin Dashboard — what admin sees after logging in
# Admin can: view students, add, edit, delete, and see charts

import tkinter as tk
from tkinter import ttk, messagebox
from file_handler import (load_all_users, load_grades_for, load_eca_for,
                           save_user, save_grades, save_eca,
                           delete_student, generate_student_id)
from models import Student
from analytics import (plot_grade_bar_chart, plot_eca_pie_chart,
                        plot_eca_vs_grades, plot_subject_radar,
                        get_performance_alerts)

# Color constants — makes it easy to reuse colors throughout the file
BG_DARK  = "#1E2A3A"   # Dark navy (main background)
BG_PANEL = "#2C3E50"   # Slightly lighter (sidebar)
BG_CARD  = "#243342"   # Card background
ACCENT   = "#4A90D9"   # Blue
GREEN    = "#2ECC71"   # Green
RED      = "#E74C3C"   # Red
YELLOW   = "#F39C12"   # Yellow/orange
WHITE    = "#FFFFFF"
GREY     = "#BDC3C7"


def launch_admin_dashboard(admin_user):

    # Create the admin window
    root = tk.Tk()
    root.title("Admin Dashboard — " + admin_user.name)
    root.geometry("1000x650")
    root.configure(bg=BG_DARK)

    # ── LEFT SIDEBAR ──────────────────────────────────────────
    sidebar = tk.Frame(root, bg=BG_PANEL, width=220)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)   # Stop sidebar from shrinking

    tk.Label(sidebar,
             text="⚙ Admin Panel",
             font=("Arial", 14, "bold"),
             fg=WHITE, bg=BG_PANEL,
             pady=15).pack()

    tk.Label(sidebar,
             text="👤 " + admin_user.name,
             font=("Arial", 10),
             fg=GREY, bg=BG_PANEL).pack()

    # Divider line
    tk.Frame(sidebar, bg="#3D4F60", height=1).pack(fill="x", padx=15, pady=15)

    # ── RIGHT CONTENT AREA ────────────────────────────────────
    content = tk.Frame(root, bg=BG_DARK)
    content.pack(side="right", fill="both", expand=True, padx=20, pady=20)

    def clear_content():
        # Remove all widgets from the content area
        for widget in content.winfo_children():
            widget.destroy()

    def page_title(text):
        # Add a big title at the top of the page
        tk.Label(content,
                 text=text,
                 font=("Arial", 16, "bold"),
                 fg=WHITE, bg=BG_DARK,
                 anchor="w").pack(fill="x", pady=(0, 15))

    def small_entry(parent, label_text, default="", disabled=False):
        # Helper: creates a label + input box pair
        # Returns the Entry widget so we can read its value later
        tk.Label(parent,
                 text=label_text,
                 font=("Arial", 10),
                 fg=GREY, bg=BG_DARK,
                 anchor="w").pack(fill="x", pady=(8, 2))

        e = tk.Entry(parent,
                     font=("Arial", 10),
                     bg=BG_PANEL, fg=WHITE,
                     insertbackground="white",
                     relief="flat",
                     highlightthickness=1,
                     highlightcolor=ACCENT,
                     highlightbackground="#3D4F60")
        e.insert(0, default)   # Pre-fill with default value

        if disabled:
            e.config(state="disabled")   # Make it read-only

        e.pack(fill="x", ipady=6)
        return e

    # ── PAGE: ALL STUDENTS ────────────────────────────────────
    def show_all_students():
        clear_content()
        page_title("📋 All Students")

        # Style the table
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
                         background=BG_CARD,
                         foreground=WHITE,
                         rowheight=28,
                         fieldbackground=BG_CARD,
                         font=("Arial", 10))
        style.configure("Treeview.Heading",
                         background=BG_PANEL,
                         foreground=ACCENT,
                         font=("Arial", 10, "bold"))
        style.map("Treeview", background=[("selected", ACCENT)])

        # Create the table with column headers
        columns = ("ID", "Name", "Username", "Age", "Gender", "Avg Grade", "ECA Count")
        table = ttk.Treeview(content, columns=columns, show="headings", height=15)

        for col in columns:
            table.heading(col, text=col)
            table.column(col, anchor="center", width=120)

        # Load all users and fill the table
        all_users = load_all_users()
        for username in all_users:
            user = all_users[username]
            if user.role == "student":
                grades    = load_grades_for(user.user_id)
                eca       = load_eca_for(user.user_id)
                eca_count = len(eca)

                if len(grades) > 0:
                    avg = round(sum(grades.values()) / len(grades), 1)
                else:
                    avg = "N/A"

                table.insert("", "end", values=(
                    user.user_id, user.name, user.username,
                    user.age, user.gender, avg, eca_count
                ))

        # Add a scrollbar
        scrollbar = ttk.Scrollbar(content, orient="vertical", command=table.yview)
        table.configure(yscrollcommand=scrollbar.set)
        table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    # ── PAGE: ADD STUDENT ─────────────────────────────────────
    def show_add_student():
        clear_content()
        page_title("➕ Add New Student")

        new_id = generate_student_id()   # Auto-generate ID like S004

        f_id     = small_entry(content, "Student ID (auto-generated):", new_id, disabled=True)
        f_name   = small_entry(content, "Full Name:")
        f_user   = small_entry(content, "Username:")
        f_age    = small_entry(content, "Age:")
        f_gender = small_entry(content, "Gender (male / female):")
        f_pass   = small_entry(content, "Password:")

        tk.Label(content, text="📚 Grades (enter 0-100 for each subject):",
                 font=("Arial", 10, "bold"), fg=ACCENT, bg=BG_DARK).pack(anchor="w", pady=(12, 4))

        # Create one entry box for each subject
        grade_entries = {}
        subjects = ["Math", "Science", "English", "History", "Computer"]
        for subject in subjects:
            grade_entries[subject] = small_entry(content, "  " + subject + ":")

        tk.Label(content, text="🏆 ECA Activities (separate with commas):",
                 font=("Arial", 10, "bold"), fg=ACCENT, bg=BG_DARK).pack(anchor="w", pady=(12, 4))

        f_eca = tk.Entry(content, font=("Arial", 10),
                          bg=BG_PANEL, fg=WHITE,
                          insertbackground="white",
                          relief="flat",
                          highlightthickness=1,
                          highlightcolor=ACCENT,
                          highlightbackground="#3D4F60")
        f_eca.pack(fill="x", ipady=6)

        def submit_new_student():
            # Collect all values from the form
            name     = f_name.get().strip()
            username = f_user.get().strip()
            age_text = f_age.get().strip()
            gender   = f_gender.get().strip().lower()
            password = f_pass.get().strip()

            # Validate: check nothing is empty
            if name == "" or username == "" or age_text == "" or password == "":
                messagebox.showwarning("Missing Fields", "Please fill in all fields.")
                return

            # Validate: age must be a number
            try:
                age = int(age_text)
            except:
                messagebox.showerror("Error", "Age must be a number.")
                return

            # Validate: gender
            if gender != "male" and gender != "female":
                messagebox.showwarning("Invalid", "Gender must be 'male' or 'female'.")
                return

            # Validate: username must be unique
            existing_users = load_all_users()
            if username in existing_users:
                messagebox.showwarning("Duplicate", "That username already exists!")
                return

            # Collect grades
            grades = {}
            for subject in grade_entries:
                val = grade_entries[subject].get().strip()
                if val != "":
                    try:
                        mark = int(val)
                        if mark < 0 or mark > 100:
                            messagebox.showwarning("Invalid", subject + " grade must be 0-100.")
                            return
                        grades[subject] = mark
                    except:
                        messagebox.showerror("Error", subject + " grade must be a number.")
                        return

            # Collect ECA
            eca_text = f_eca.get().strip()
            if eca_text == "":
                eca_list = []
            else:
                eca_list = [a.strip() for a in eca_text.split(",")]

            # Save everything
            new_student = Student(new_id, name, username, age, gender)
            save_user(new_student, password)
            save_grades(new_id, grades)
            save_eca(new_id, eca_list)

            messagebox.showinfo("Success", name + " added successfully with ID " + new_id + "!")
            show_all_students()   # Go back to the student list

        tk.Button(content,
                  text="  ✅  Save New Student  ",
                  command=submit_new_student,
                  font=("Arial", 10, "bold"),
                  bg=GREEN, fg="white",
                  relief="flat", cursor="hand2",
                  padx=8, pady=8).pack(pady=15, anchor="w")

    # ── PAGE: EDIT STUDENT ────────────────────────────────────
    def show_edit_student():
        clear_content()
        page_title("✏ Edit Student Record")

        all_users = load_all_users()

        # Build list of students only
        students = {}
        for username in all_users:
            user = all_users[username]
            if user.role == "student":
                students[user.user_id] = user

        if len(students) == 0:
            tk.Label(content, text="No students found.",
                     fg=GREY, bg=BG_DARK, font=("Arial", 12)).pack(pady=40)
            return

        # Dropdown to pick which student to edit
        tk.Label(content, text="Select a student to edit:",
                 fg=GREY, bg=BG_DARK, font=("Arial", 11)).pack(anchor="w", pady=(0, 5))

        selected = tk.StringVar()
        options  = []
        for uid in students:
            options.append(uid + " — " + students[uid].name)

        dropdown = ttk.Combobox(content, textvariable=selected,
                                values=options, state="readonly",
                                font=("Arial", 11), width=35)
        dropdown.pack(anchor="w", pady=(0, 15))

        # Frame that holds the edit form (updates when student is selected)
        edit_area = tk.Frame(content, bg=BG_DARK)
        edit_area.pack(fill="both", expand=True)

        def load_student_for_editing(event=None):
            # Clear old form
            for widget in edit_area.winfo_children():
                widget.destroy()

            selection = selected.get()
            if selection == "":
                return

            # Get the student ID from "S001 — Bibhuti Bhattarai"
            uid     = selection.split("—")[0].strip()
            student = students[uid]
            grades  = load_grades_for(uid)
            eca     = load_eca_for(uid)

            # Grade entry boxes
            tk.Label(edit_area, text="📚 Grades:",
                     font=("Arial", 10, "bold"), fg=ACCENT, bg=BG_DARK).pack(anchor="w", pady=(0, 5))

            grade_entries = {}
            for subject in grades:
                row = tk.Frame(edit_area, bg=BG_DARK)
                row.pack(anchor="w", pady=2)

                tk.Label(row, text="  " + subject + ":",
                         fg=GREY, bg=BG_DARK,
                         width=12, anchor="w",
                         font=("Arial", 10)).pack(side="left")

                e = tk.Entry(row, font=("Arial", 10),
                             bg=BG_PANEL, fg=WHITE,
                             insertbackground="white",
                             relief="flat",
                             highlightthickness=1,
                             highlightcolor=ACCENT,
                             highlightbackground="#3D4F60")
                e.insert(0, str(grades[subject]))
                e.pack(side="left", ipady=5, ipadx=5)
                grade_entries[subject] = e

            # ECA entry
            tk.Label(edit_area, text="\n🏆 ECA (comma-separated):",
                     font=("Arial", 10, "bold"), fg=ACCENT, bg=BG_DARK).pack(anchor="w")

            eca_entry = tk.Entry(edit_area, font=("Arial", 10),
                                 bg=BG_PANEL, fg=WHITE,
                                 insertbackground="white",
                                 relief="flat",
                                 highlightthickness=1,
                                 highlightcolor=ACCENT,
                                 highlightbackground="#3D4F60")
            eca_entry.insert(0, ", ".join(eca))
            eca_entry.pack(anchor="w", fill="x", ipady=6, pady=(4, 0))

            def save_changes():
                # Collect and validate grade values
                new_grades = {}
                for subject in grade_entries:
                    try:
                        mark = int(grade_entries[subject].get().strip())
                        if mark < 0 or mark > 100:
                            messagebox.showwarning("Invalid", subject + " must be 0-100.")
                            return
                        new_grades[subject] = mark
                    except:
                        messagebox.showerror("Error", subject + " must be a number.")
                        return

                # Collect ECA
                new_eca = [a.strip() for a in eca_entry.get().split(",") if a.strip() != ""]

                save_grades(uid, new_grades)
                save_eca(uid, new_eca)
                messagebox.showinfo("Saved", student.name + "'s record has been updated!")

            tk.Button(edit_area,
                      text="  💾  Save Changes  ",
                      command=save_changes,
                      font=("Arial", 10, "bold"),
                      bg=ACCENT, fg="white",
                      relief="flat", cursor="hand2",
                      padx=8, pady=7).pack(pady=12, anchor="w")

        dropdown.bind("<<ComboboxSelected>>", load_student_for_editing)

    # ── PAGE: DELETE STUDENT ──────────────────────────────────
    def show_delete_student():
        clear_content()
        page_title("🗑 Delete Student")

        all_users = load_all_users()
        students  = {}
        for username in all_users:
            user = all_users[username]
            if user.role == "student":
                students[user.user_id] = user

        if len(students) == 0:
            tk.Label(content, text="No students found.",
                     fg=GREY, bg=BG_DARK, font=("Arial", 12)).pack(pady=40)
            return

        tk.Label(content, text="Select a student to permanently delete:",
                 fg=GREY, bg=BG_DARK, font=("Arial", 11)).pack(anchor="w", pady=(0, 8))

        selected = tk.StringVar()
        options  = []
        for uid in students:
            options.append(uid + " — " + students[uid].name)

        ttk.Combobox(content, textvariable=selected,
                     values=options, state="readonly",
                     font=("Arial", 11),
                     width=35).pack(anchor="w", pady=5)

        def do_delete():
            selection = selected.get()
            if selection == "":
                messagebox.showwarning("Nothing Selected", "Please select a student first.")
                return

            uid     = selection.split("—")[0].strip()
            student = students[uid]

            # Ask for confirmation before deleting
            confirmed = messagebox.askyesno(
                "Confirm Delete",
                "Are you sure you want to delete " + student.name + "?\nThis cannot be undone."
            )

            if confirmed:
                delete_student(student.user_id, student.username)
                messagebox.showinfo("Deleted", student.name + " has been removed.")
                show_all_students()

        tk.Button(content,
                  text="  🗑  Delete Student  ",
                  command=do_delete,
                  font=("Arial", 10, "bold"),
                  bg=RED, fg="white",
                  relief="flat", cursor="hand2",
                  padx=8, pady=8).pack(pady=20, anchor="w")

    # ── PAGE: ANALYTICS ───────────────────────────────────────
    def show_analytics():
        clear_content()
        page_title("📊 Analytics Dashboard")

        # Show performance alerts (students below 65%)
        alerts = get_performance_alerts()

        if len(alerts) > 0:
            alert_frame = tk.Frame(content, bg="#4A1A1A",
                                   highlightthickness=1,
                                   highlightbackground=RED)
            alert_frame.pack(fill="x", pady=(0, 15), padx=5)

            tk.Label(alert_frame,
                     text="⚠  Students Below Pass Mark (65%):",
                     fg=RED, bg="#4A1A1A",
                     font=("Arial", 11, "bold"),
                     pady=8).pack(anchor="w", padx=10)

            for name, uid, avg in alerts:
                tk.Label(alert_frame,
                         text="   • " + name + " (" + uid + ") — Average: " + str(avg) + "% → Needs academic support",
                         fg=YELLOW, bg="#4A1A1A",
                         font=("Arial", 10)).pack(anchor="w", padx=10)

            tk.Frame(alert_frame, bg="#4A1A1A", height=8).pack()

        else:
            tk.Label(content,
                     text="✅ All students are passing (above 65%).",
                     fg=GREEN, bg=BG_DARK,
                     font=("Arial", 10)).pack(anchor="w", pady=(0, 15))

        # Chart buttons
        button_frame = tk.Frame(content, bg=BG_DARK)
        button_frame.pack(anchor="w")

        def chart_button(text, command, color):
            tk.Button(button_frame,
                      text="  " + text + "  ",
                      command=command,
                      font=("Arial", 10, "bold"),
                      bg=color, fg="white",
                      relief="flat", cursor="hand2",
                      padx=10, pady=8).pack(fill="x", pady=5)

        chart_button("📊 Average Grade Bar Chart",  plot_grade_bar_chart,  "#4A90D9")
        chart_button("🥧 ECA Popularity Pie Chart", plot_eca_pie_chart,    "#9B59B6")
        chart_button("📈 ECA vs Grades Scatter",    plot_eca_vs_grades,    "#2ECC71")

        # Individual radar chart buttons for each student
        tk.Label(button_frame,
                 text="\n🕸  Individual Radar Charts:",
                 fg=ACCENT, bg=BG_DARK,
                 font=("Arial", 10, "bold")).pack(anchor="w")

        all_users = load_all_users()
        for username in all_users:
            user = all_users[username]
            if user.role == "student":
                # lambda with default args to avoid closure issue
                tk.Button(button_frame,
                          text="  🕸 " + user.name + "  ",
                          command=lambda uid=user.user_id, n=user.name: plot_subject_radar(uid, n),
                          font=("Arial", 9),
                          bg=BG_PANEL, fg=WHITE,
                          relief="flat", cursor="hand2",
                          padx=8, pady=6).pack(fill="x", pady=3)

    # ── SIDEBAR NAVIGATION BUTTONS ────────────────────────────
    nav_pages = [
        ("📋  All Students",    show_all_students),
        ("➕  Add Student",     show_add_student),
        ("✏   Edit Records",   show_edit_student),
        ("🗑   Delete Student", show_delete_student),
        ("📊  Analytics",       show_analytics),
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

    # Logout button at bottom of sidebar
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

    # Show All Students as the default page when dashboard opens
    show_all_students()
    root.mainloop()