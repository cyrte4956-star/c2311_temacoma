import random

class Student:
    def __init__(self, name):
        self.name = name
        self.gladness = 50
        self.progress = 0
        self.money = 1000
        self.alive = True

    def to_study(self):
        print("time to study")
        self.progress += 0.12
        self.gladness -= 5

    def to_sleep(self):
        print("i will sleep")
        self.gladness += 5
        self.progress -= 0.1

    def to_chill(self):
        print("rest time")
        self.gladness += 3

    def to_work(self):
        print("time to work")
        self.money += 200
        self.gladness -= 3

    def is_alive(self):
        if self.progress < -0.5:
            print("cast out...")
            self.alive = False
        elif self.gladness <= 0:
            print("depression")
            self.alive = False
        elif self.progress > 5:
            print("passed externall")
            self.alive = False

    def end_of_day(self):
        print(f"gladness = {self.gladness}")
        print(f"progress = {self.progress}")
        print(f"money = {self.money}")

    def live(self, day):
        mess = f"day {day} {self.name} life"
        print(f"{mess:=^50}")
        live_cube = random.randint(1, 4)

        if live_cube == 1:
            self.to_study()
        elif live_cube == 2:
            self.to_sleep()
        elif live_cube == 3:
            self.to_chill()
        elif live_cube == 4:
            self.to_work()

        self.end_of_day()
        self.is_alive()


first_stud = Student(name="tema")
second_stud = Student(name="coma")

for day in range(365):
    if first_stud.alive:
        first_stud.live(day)
    if second_stud.alive:
        second_stud.live(day)