# analytics.py
# This file creates all the charts and graphs
# Uses matplotlib library for drawing charts

import matplotlib
matplotlib.use("TkAgg")   # Tell matplotlib to use Tkinter window

import matplotlib.pyplot as plt   # pyplot is what actually draws charts
import numpy as np                # numpy helps with the radar chart math

from file_handler import load_all_grades, load_all_eca, load_all_users


def get_student_names():
    # Returns a dictionary of { user_id: name } for all students
    users = load_all_users()
    names = {}
    for username in users:
        user = users[username]
        if user.role == "student":
            names[user.user_id] = user.name
    return names


def plot_grade_bar_chart():
    # Draw a bar chart showing each student's average grade
    # Red bar = below 65 (needs help), Blue bar = passing

    all_grades = load_all_grades()
    names      = get_student_names()

    student_ids = list(all_grades.keys())
    averages    = []
    labels      = []
    colors      = []

    for sid in student_ids:
        grades = all_grades[sid]
        if len(grades) > 0:
            avg = round(sum(grades.values()) / len(grades), 2)
        else:
            avg = 0

        averages.append(avg)
        labels.append(names.get(sid, sid))   # Use name if found, else ID

        if avg < 65:
            colors.append("#E74C3C")   # Red for below threshold
        else:
            colors.append("#4A90D9")   # Blue for passing

    # Create the chart
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(labels, averages, color=colors, width=0.5)

    # Add number labels on top of each bar
    for bar, avg in zip(bars, averages):
        ax.text(
            bar.get_x() + bar.get_width() / 2,  # X position (center of bar)
            bar.get_height() + 1,                # Y position (just above bar)
            str(avg),                            # Text to show
            ha="center", fontweight="bold"
        )

    # Draw a dashed line at 65 to show the pass threshold
    ax.axhline(y=65, color="#F39C12", linestyle="--", label="Pass Mark (65)")
    ax.set_ylim(0, 105)                      # Y axis from 0 to 105
    ax.set_title("Student Average Grades")   # Chart title
    ax.set_xlabel("Student")
    ax.set_ylabel("Average (%)")
    ax.legend()
    plt.tight_layout()
    plt.show()


def plot_subject_radar(user_id, student_name):
    # Draw a radar (spider web) chart for one student's subject grades

    all_grades = load_all_grades()
    grades     = all_grades.get(user_id, {})

    if len(grades) == 0:
        return   # No data, don't draw anything

    subjects = list(grades.keys())    # ["Math", "Science", ...]
    values   = list(grades.values())  # [85, 78, ...]
    N        = len(subjects)          # Number of subjects

    # Calculate the angle for each subject on the circle
    angles = []
    for n in range(N):
        angle = n / float(N) * 2 * 3.14159
        angles.append(angle)

    # Close the shape by repeating the first value at the end
    angles = angles + [angles[0]]
    values = values + [values[0]]

    # Create a polar (circular) plot
    fig, ax = plt.subplots(figsize=(6, 6), subplot_kw=dict(polar=True))
    ax.plot(angles, values, color="#4A90D9", linewidth=2)
    ax.fill(angles, values, color="#4A90D9", alpha=0.25)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(subjects, fontsize=11)
    ax.set_ylim(0, 100)
    ax.set_title(student_name + "'s Grades", fontsize=13, pad=20)
    plt.tight_layout()
    plt.show()


def plot_eca_pie_chart():
    # Draw a pie chart showing which ECA activities are most popular

    all_eca        = load_all_eca()
    activity_count = {}   # Count how many students do each activity

    for uid in all_eca:
        eca_list = all_eca[uid]
        for activity in eca_list:
            activity = activity.strip()
            if activity != "":
                if activity in activity_count:
                    activity_count[activity] = activity_count[activity] + 1
                else:
                    activity_count[activity] = 1

    if len(activity_count) == 0:
        return

    labels = list(activity_count.keys())
    sizes  = list(activity_count.values())
    colors = ["#4A90D9", "#E74C3C", "#2ECC71", "#F39C12", "#9B59B6", "#1ABC9C"]

    fig, ax = plt.subplots(figsize=(7, 6))
    ax.pie(sizes, labels=labels,
           colors=colors[:len(labels)],
           autopct="%1.1f%%",          # Show percentage on each slice
           startangle=140)
    ax.set_title("ECA Activity Popularity")
    plt.tight_layout()
    plt.show()


def plot_eca_vs_grades():
    # Draw a scatter plot: number of ECA activities vs average grade
    # This shows if doing more ECA affects grades

    all_grades = load_all_grades()
    all_eca    = load_all_eca()
    names      = get_student_names()

    x_values = []   # ECA count
    y_values = []   # Average grade
    labels   = []   # Student names for labeling dots

    for uid in all_grades:
        grades = all_grades[uid]
        if len(grades) > 0:
            avg       = round(sum(grades.values()) / len(grades), 2)
            eca_count = len(all_eca.get(uid, []))
            x_values.append(eca_count)
            y_values.append(avg)
            labels.append(names.get(uid, uid))

    if len(x_values) == 0:
        return

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(x_values, y_values, color="#2ECC71", s=120)

    # Label each dot with the student's name
    for i in range(len(labels)):
        ax.annotate(labels[i], (x_values[i], y_values[i]),
                    textcoords="offset points", xytext=(8, 4))

    ax.axhline(y=65, color="#E74C3C", linestyle="--", label="Pass Mark (65)")
    ax.set_xlabel("Number of ECA Activities")
    ax.set_ylabel("Average Grade (%)")
    ax.set_title("ECA Involvement vs Academic Performance")
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.show()


def get_performance_alerts():
    # Return a list of students whose average is below 65
    # Returns: [ ("Bibhuti", "S001", 58.0), ... ]

    all_grades = load_all_grades()
    names      = get_student_names()
    alerts     = []

    for uid in all_grades:
        grades = all_grades[uid]
        if len(grades) > 0:
            avg = round(sum(grades.values()) / len(grades), 2)
            if avg < 65:
                name = names.get(uid, uid)
                alerts.append((name, uid, avg))

    return alerts