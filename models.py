# models.py
# This file contains our "blueprints" (classes) for users
# Think of a class like a cookie cutter — it defines the shape

class User:
    # This is the BASE class — all users share these basic details
    def __init__(self, user_id, name, username, age, gender, role):
        # __init__ runs automatically when we create a new User
        # "self" means "this specific user object"
        self.user_id  = user_id    # e.g. S001
        self.name     = name       # e.g. Bibhuti Bhattarai
        self.username = username   # e.g. bibhuti
        self.age      = age        # e.g. 19
        self.gender   = gender     # e.g. female
        self.role     = role       # e.g. student or admin

    def to_file_string(self):
        # This converts the user back into one line for saving to file
        # e.g. "S001,Bibhuti Bhattarai,bibhuti,19,female,student"
        return f"{self.user_id},{self.name},{self.username},{self.age},{self.gender},{self.role}"


class Student(User):
    # Student INHERITS from User — it gets everything User has, PLUS more
    # This is called Inheritance (an OOP concept)
    def __init__(self, user_id, name, username, age, gender):
        # Call the parent (User) constructor first
        super().__init__(user_id, name, username, age, gender, role="student")
        self.grades = {}   # Empty dictionary to store subject grades
        self.eca    = []   # Empty list to store ECA activities

    def set_grades(self, grades_dict):
        # Store the grades dictionary into this student
        self.grades = grades_dict

    def set_eca(self, eca_list):
        # Store the ECA list into this student
        self.eca = eca_list

    def get_average(self):
        # Calculate the average of all grades
        if len(self.grades) == 0:
            return 0   # No grades yet, return 0
        total = sum(self.grades.values())   # Add all marks together
        count = len(self.grades)            # How many subjects
        return round(total / count, 2)      # Divide and round to 2 decimal places


class Admin(User):
    # Admin also INHERITS from User, but with role = "admin"
    def __init__(self, user_id, name, username, age, gender):
        super().__init__(user_id, name, username, age, gender, role="admin")