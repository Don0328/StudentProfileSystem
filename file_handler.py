# file_handler.py
# This file handles ALL reading and writing to our .txt files
# Think of it as the "librarian" of our program

import os  # os lets us work with file paths and folders

# Build the path to the data folder
# os.path.dirname(__file__) = folder where this script is
# os.path.join joins folder + filename safely
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

# Full paths to each data file
USERS_FILE     = os.path.join(DATA_DIR, "users.txt")
PASSWORDS_FILE = os.path.join(DATA_DIR, "passwords.txt")
GRADES_FILE    = os.path.join(DATA_DIR, "grades.txt")
ECA_FILE       = os.path.join(DATA_DIR, "eca.txt")


def read_lines(filepath):
    # Read all lines from a file and return them as a list
    # Each item in the list = one line from the file
    try:
        file = open(filepath, "r")        # Open file for reading
        lines = file.readlines()          # Read every line into a list
        file.close()                      # Always close the file after

        clean_lines = []
        for line in lines:
            line = line.strip()           # Remove spaces/newlines from edges
            if line != "":               # Skip empty lines
                clean_lines.append(line)

        return clean_lines

    except FileNotFoundError:
        return []   # If file doesn't exist yet, return empty list


def write_lines(filepath, lines):
    # Write a list of strings into a file (one string per line)
    file = open(filepath, "w")            # Open file for writing (overwrites)
    file.write("\n".join(lines))          # Join list with newlines and write
    file.close()                          # Close the file


def load_all_users():
    # Read users.txt and build a dictionary of user objects
    # Returns: { "bibhuti": Student object, "admin": Admin object, ... }

    from models import Student, Admin    # Import here to avoid circular imports

    users = {}   # Start with an empty dictionary

    lines = read_lines(USERS_FILE)

    for line in lines:
        # Each line looks like: S001,Bibhuti Bhattarai,bibhuti,19,female,student
        parts = line.split(",")          # Split by comma into a list
        
        if len(parts) != 6:             # Skip if the line doesn't have 6 parts
            continue

        user_id  = parts[0]   # S001
        name     = parts[1]   # Bibhuti Bhattarai
        username = parts[2]   # bibhuti
        gender   = parts[4]   # female
        role     = parts[5]   # student

        # Convert age to integer (it's stored as text in the file)
        try:
            age = int(parts[3])
        except:
            age = 0

        # Create the right type of object based on role
        if role == "admin":
            users[username] = Admin(user_id, name, username, age, gender)
        else:
            users[username] = Student(user_id, name, username, age, gender)

    return users


def load_passwords():
    # Read passwords.txt and return a dictionary
    # Returns: { "bibhuti": "bibhuti123", "admin": "admin123", ... }

    passwords = {}

    lines = read_lines(PASSWORDS_FILE)

    for line in lines:
        # Each line looks like: bibhuti,bibhuti123
        parts = line.split(",")
        if len(parts) == 2:
            username = parts[0]
            password = parts[1]
            passwords[username] = password

    return passwords


def load_grades_for(user_id):
    # Read grades.txt and return grades for ONE specific student
    # Returns: { "Math": 85, "Science": 78, ... }

    lines = read_lines(GRADES_FILE)

    for line in lines:
        # Each line looks like: S001,Math,85,Science,78,English,90,...
        parts = line.split(",")

        if parts[0] == user_id:          # Found the right student
            grades = {}
            i = 1                        # Start from index 1 (skip the ID)
            while i + 1 < len(parts):   # Loop through subject-mark pairs
                subject = parts[i]
                try:
                    mark = int(parts[i + 1])
                    grades[subject] = mark
                except:
                    pass
                i = i + 2               # Jump to next pair

            return grades

    return {}   # Student not found, return empty dictionary


def load_eca_for(user_id):
    # Read eca.txt and return ECA list for ONE specific student
    # Returns: ["Football", "Chess Club", "Drama"]

    lines = read_lines(ECA_FILE)

    for line in lines:
        # Each line looks like: S001,Football,Chess Club,Drama
        parts = line.split(",")

        if parts[0] == user_id:
            return parts[1:]    # Return everything after the ID

    return []   # Student not found


def load_all_grades():
    # Load grades for ALL students
    # Returns: { "S001": {"Math": 85, ...}, "S002": {...}, ... }

    all_grades = {}
    lines = read_lines(GRADES_FILE)

    for line in lines:
        parts = line.split(",")
        if len(parts) < 3:
            continue
        uid = parts[0]
        grades = {}
        i = 1
        while i + 1 < len(parts):
            try:
                grades[parts[i]] = int(parts[i + 1])
            except:
                pass
            i = i + 2
        all_grades[uid] = grades

    return all_grades


def load_all_eca():
    # Load ECA for ALL students
    # Returns: { "S001": ["Football", "Chess"], ... }

    all_eca = {}
    lines = read_lines(ECA_FILE)

    for line in lines:
        parts = line.split(",")
        if len(parts) >= 1:
            all_eca[parts[0]] = parts[1:]

    return all_eca


def save_user(user_obj, password):
    # Add a NEW user to users.txt and their password to passwords.txt

    # Add to users.txt
    lines = read_lines(USERS_FILE)
    lines.append(user_obj.to_file_string())
    write_lines(USERS_FILE, lines)

    # Add to passwords.txt
    pass_lines = read_lines(PASSWORDS_FILE)
    pass_lines.append(f"{user_obj.username},{password}")
    write_lines(PASSWORDS_FILE, pass_lines)


def save_grades(user_id, grades_dict):
    # Save (or update) grades for a student in grades.txt

    lines = read_lines(GRADES_FILE)

    # Build the new line: S001,Math,85,Science,78,...
    new_line = user_id
    for subject in grades_dict:
        mark = grades_dict[subject]
        new_line = new_line + "," + subject + "," + str(mark)

    # Check if student already has a grades line — if yes, replace it
    updated = False
    for i in range(len(lines)):
        if lines[i].startswith(user_id + ","):
            lines[i] = new_line
            updated = True
            break

    if updated == False:
        lines.append(new_line)   # No existing line found, so add new

    write_lines(GRADES_FILE, lines)


def save_eca(user_id, eca_list):
    # Save (or update) ECA activities for a student in eca.txt

    lines = read_lines(ECA_FILE)
    new_line = user_id + "," + ",".join(eca_list)

    updated = False
    for i in range(len(lines)):
        if lines[i].startswith(user_id + ","):
            lines[i] = new_line
            updated = True
            break

    if updated == False:
        lines.append(new_line)

    write_lines(ECA_FILE, lines)


def update_user_profile(username, new_name, new_age, new_gender):
    # Update name, age, gender for an existing user in users.txt

    lines = read_lines(USERS_FILE)

    for i in range(len(lines)):
        parts = lines[i].split(",")
        if len(parts) == 6 and parts[2] == username:
            parts[1] = new_name
            parts[3] = str(new_age)
            parts[4] = new_gender
            lines[i] = ",".join(parts)   # Rejoin with commas
            break

    write_lines(USERS_FILE, lines)


def delete_student(user_id, username):
    # Remove a student from ALL four files

    # Remove from users.txt
    lines = read_lines(USERS_FILE)
    new_lines = []
    for line in lines:
        if not line.startswith(user_id + ","):
            new_lines.append(line)
    write_lines(USERS_FILE, new_lines)

    # Remove from passwords.txt
    lines = read_lines(PASSWORDS_FILE)
    new_lines = []
    for line in lines:
        if not line.startswith(username + ","):
            new_lines.append(line)
    write_lines(PASSWORDS_FILE, new_lines)

    # Remove from grades.txt
    lines = read_lines(GRADES_FILE)
    new_lines = []
    for line in lines:
        if not line.startswith(user_id + ","):
            new_lines.append(line)
    write_lines(GRADES_FILE, new_lines)

    # Remove from eca.txt
    lines = read_lines(ECA_FILE)
    new_lines = []
    for line in lines:
        if not line.startswith(user_id + ","):
            new_lines.append(line)
    write_lines(ECA_FILE, new_lines)


def generate_student_id():
    # Auto-generate the next student ID
    # Looks at existing IDs and adds 1
    # e.g. if S003 exists, returns S004

    lines = read_lines(USERS_FILE)
    max_number = 0

    for line in lines:
        parts = line.split(",")
        if len(parts) > 0 and parts[0].startswith("S"):
            try:
                number = int(parts[0][1:])   # Get the number after "S"
                if number > max_number:
                    max_number = number
            except:
                pass

    new_number = max_number + 1
    # zfill(3) adds leading zeros: 4 becomes "004"
    return "S" + str(new_number).zfill(3)