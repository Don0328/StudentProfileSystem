# auth.py
# This file handles LOGIN — checking username and password

from file_handler import load_all_users, load_passwords, load_grades_for, load_eca_for


def authenticate(username, password):
    # Check if the username + password are correct
    # Returns (True, user_object) if correct
    # Returns (False, "error message") if wrong

    try:
        # Load all users and passwords from files
        all_users     = load_all_users()
        all_passwords = load_passwords()

        # Step 1: Does this username exist?
        if username not in all_users:
            return False, "Username not found. Please try again."

        # Step 2: Is the password correct?
        if all_passwords.get(username) != password:
            return False, "Incorrect password. Please try again."

        # Step 3: Login successful — get the user object
        user = all_users[username]

        # If it's a student, also load their grades and ECA
        if user.role == "student":
            grades = load_grades_for(user.user_id)
            eca    = load_eca_for(user.user_id)
            user.set_grades(grades)
            user.set_eca(eca)

        return True, user   # Login successful!

    except Exception as e:
        # Something unexpected went wrong
        return False, "System error: " + str(e)