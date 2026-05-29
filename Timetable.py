# ------------------------------------------------------------
# University Timetable Generator
# Each section has 1 free hour per day (plus lunch)
# Subjects distributed fairly across the week
# ------------------------------------------------------------
import random
import pandas as pd

class TimetableCSP:
    def __init__(self, subjects, teachers, rooms, days, periods, sections, lunch_period, subject_frequency):
        # CO1: Problem formulation — defining state variables
        self.subjects = subjects
        self.teachers = teachers
        self.rooms = rooms
        self.days = days
        self.periods = periods
        self.sections = sections
        self.lunch_period = lunch_period
        self.subject_frequency = subject_frequency
        self.assignments = {sec: {} for sec in range(1, sections+1)}

    def is_valid(self, section, day, period, teacher):
        # CO3: Constraint propagation — avoid teacher conflicts across sections
        for sec in self.assignments:
            if (day, period) in self.assignments[sec]:
                for (_, t, _) in self.assignments[sec][(day, period)]:
                    if t == teacher:
                        return False
        return True

    def generate(self):
        # CO2: Search algorithm — systematic filling of timetable slots
        subject_quota = {sec: self.subject_frequency.copy() for sec in range(1, self.sections+1)}

        for sec in range(1, self.sections+1):
            for day in self.days:
                # CO5: Probabilistic reasoning — random free hour selection
                free_hour = random.choice([p for p in range(1, self.periods+1) if p != self.lunch_period])

                for period in range(1, self.periods+1):
                    if period == self.lunch_period:
                        continue
                    if period == free_hour:
                        # CO4: Utility evaluation — balancing workload with free hour
                        self.assignments[sec][(day, period)] = [("Free Hour", "-", "-")]
                        continue

                    # Pick a subject with quota left
                    available_subjects = [s for s in self.subjects if subject_quota[sec][s] > 0]
                    if not available_subjects:
                        # Reset quotas if exhausted
                        subject_quota[sec] = self.subject_frequency.copy()
                        available_subjects = self.subjects

                    subject = random.choice(available_subjects)
                    teacher = random.choice(self.teachers)
                    room = random.choice(self.rooms)

                    if self.is_valid(sec, day, period, teacher):
                        self.assignments[sec][(day, period)] = [(subject, teacher, room)]
                        subject_quota[sec][subject] -= 1

        # CO6: Combined reasoning — integrating constraints, quotas, and free hours
        return self.assignments


# ------------------ User Input ------------------
# CO1: Python essentials — input handling
num_subjects = int(input("Enter number of subjects: "))
subjects = [input(f"Enter name of subject {i+1}: ") for i in range(num_subjects)]

num_sections = int(input("Enter number of sections: "))

num_teachers_per_subject = int(input("Enter number of teachers per subject: "))
teachers = [f"Teacher{i+1}" for i in range(num_subjects * num_teachers_per_subject)]

rooms = [f"{floor}{room}" for floor in range(1, 4) for room in range(101, 107)]

days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
periods = 7
lunch_period = 4

# Subject frequency per week (adjust as needed)
subject_frequency = {sub: 5 for sub in subjects}

# ------------------ Solve Timetable ------------------
csp = TimetableCSP(subjects, teachers, rooms, days, periods, num_sections, lunch_period, subject_frequency)
solution = csp.generate()

# ------------------ Display Timetable ------------------
for sec in range(1, num_sections+1):
    print(f"\nGenerated Timetable for Section {sec}:\n")
    timetable = {day: ["Lunch Break" if i+1 == lunch_period else "" for i in range(periods)] for day in days}
    for (day, period), entries in solution[sec].items():
        if period != lunch_period:
            timetable[day][period-1] = "; ".join([f"{sub} ({t}, R{r})" if sub != "Free Hour" else "Free Hour" for sub, t, r in entries])
    df = pd.DataFrame(timetable, index=[f"Period {i}" for i in range(1, periods+1)])
    print(df.to_string())
