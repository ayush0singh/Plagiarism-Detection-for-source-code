class Student:
    def __init__(self, name, roll):
        self.name = name
        self.roll = roll

    def display(self):
        return f"{self.name}-{self.roll}"


student = Student("Asha", 21)
print(student.display())
