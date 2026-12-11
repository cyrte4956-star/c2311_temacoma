
import random

brand_off_car = {
    'BMW': {'fuel':100, 'strength':100, 'consumption':6},
    'lada': {'fuel':50, 'strength':40, 'consumption':10},
    'Volvo': {'fuel':120, 'strength':150, 'consumption':8},
    'Ferrari': {'fuel':80, 'strength':120, 'consumption':14}
}

job_list = {
    'Java developer':{'salary':50, 'gladness_less':10},
    'Python developer': {'salary': 40, 'gladness_less': 3},
    'C++ developer': {'salary': 100, 'gladness_less': 25},
    'Rust developer': {'salary': 150, 'gladness_less': 1}
}


class Pet:
    def __init__(self, name='Barsyk'):
        self.name = name
        self.hunger = 50
        self.happiness = 50

    def eat(self):
        self.hunger += 10
        if self.hunger > 100:
            self.hunger = 100
        print(f'{self.name} ate food')

    def play(self):
        self.happiness += 10
        self.hunger -= 5
        if self.happiness > 100:
            self.happiness = 100
        print(f'playing with {self.name}')

    def show_status(self):
        print(f'{self.name}: hunger - {self.hunger}, happiness - {self.happiness}')


class human:
    def __init__(self, name='human', job=None, home=None, car=None):
        self.name = name
        self.money = 100
        self.gladness = 50
        self.satiety = 50
        self.job = job
        self.home = home
        self.car = car
        self.pet = None

    def get_home(self):
        self.home = House()

    def get_car(self):
        self.car = Auto(brand_off_car)

    def get_pet(self):
        self.pet = Pet()
        print(f'i got a pet named {self.pet.name}')

    def feed_pet(self):
        if self.pet:
            self.pet.eat()
        else:
            print('i have no pet')

    def play_with_pet(self):
        if self.pet:
            self.pet.play()
            self.gladness += 5
        else:
            print('i have no pet')

    def get_job(self):
        if self.car.drive():
            pass
        else:
            self.to_repair()
            return
        self.job = Job(job_list)

    def eat(self):
        if self.home.food <= 0:
            self.shopping('food')
        else:
            if self.satiety >= 100:
                self.satiety = 100
            self.satiety += 5
            self.home.food -= 5

    def work(self):
        if self.car.drive():
            pass
        else:
            if self.car.fuel < 20:
                self.shopping('fuel')
                return
        self.money += self.job.salary
        self.gladness += self.job.gladness_less
        self.satiety -= 4

    def shopping(self, manage):
        if self.car.drive():
            pass
        else:
            if self.car.fuel < 20:
                manage = 'fuel'
            else:
                self.to_repair()
                return
        if manage == 'fuel':
            print('i bought fuel')
            self.money -= 100
            self.car.fuel += 100
        elif manage == 'food':
            print('bought food')
            self.money -= 50
            self.home.food += 50
        elif manage == 'delicacies':
            print('hooray! delicious')
            self.gladness += 10
            self.satiety += 2
            self.money -= 15

    def chill(self):
        self.gladness += 10
        self.home.mess += 5

    def clean_home(self):
        self.gladness -= 5
        self.home.mess = 0

    def to_repair(self):
        self.car.strength -= 100
        self.money -= 50

    def days_indexes(self, day):
        m = f'today the {day} of {self.name}"s live'
        print(f'{m:=^50}', '\n')
        human_indexes = self.name + "'s indexes"
        print(f'{human_indexes:-^50}', '\n')
        print(f'money - {self.money}')
        print(f'satiety - {self.satiety}')
        print(f'gladness - {self.gladness}')

        home_ind = 'home indexes'
        print(f'{home_ind:_^50}', '\n')
        print(f'food - {self.home.food}')
        print(f'mess - {self.home.mess}')

        car_ind = f'{self.car.brand} car indexes'
        print(f'{car_ind:#^50}', '\n')
        print(f'fuel - {self.car.fuel}')
        print(f'strength - {self.car.strength}')

        if self.pet:
            self.pet.show_status()

    def is_alive(self):
        if self.gladness < 0:
            print('depression')
            return False
        if self.satiety < 0:
            print('dead')
            return False
        if self.money < -500:
            print('bankrupt')
            return False

    def live(self, day):
        if self.is_alive() == False:
            return False

        if self.home is None:
            print('settled in the house')
            self.get_home()

        if self.car is None:
            self.get_car()
            print(f'i bought a car {self.car.brand}')

        if self.job is None:
            self.get_job()
            if self.job:
                print(f'i get a job {self.job.job} with salary {self.job.salary}')

        if self.pet is None:
            self.get_pet()

        self.days_indexes(day)

        dice = random.randint(1, 5)

        if self.satiety < 20:
            print('i will go eat')
            self.eat()
        elif self.gladness < 20:
            if self.home.mess > 15:
                print('i will clean the home')
                self.clean_home()
            else:
                print('let`s chill')
                self.chill()
        elif self.money < 0:
            print('start working')
            self.work()
        elif self.car.strength < 15:
            print('i need to repair my car')
            self.to_repair()
        elif dice == 1:
            print('lets chill')
            self.chill()
        elif dice == 2:
            print('start working')
            self.work()
        elif dice == 3:
            print('clean time')
            self.clean_home()
        elif dice == 4:
            print('time to treats')
            self.shopping('delicacies')
        elif dice == 5:
            print('time to play with pet')
            self.play_with_pet()


class Auto:
    def __init__(self, brand_list):
        self.brand = random.choice(list(brand_list))
        self.fuel = brand_list[self.brand]['fuel']
        self.strength = brand_list[self.brand]['strength']
        self.consumption = brand_list[self.brand]['consumption']

    def drive(self):
        if self.strength > 0 and self.fuel > self.consumption:
            self.fuel -= self.consumption
            self.strength -= 1
            return True
        else:
            print('car can`t move')
            return False


class House:
    def __init__(self):
        self.mess = 0
        self.food = 0


class Job:
    def __init__(self, job_list):
        self.job = random.choice(list(job_list))
        self.salary = job_list[self.job]['salary']
        self.gladness_less = job_list[self.job]['gladness_less']


hum1 = human(name='tema')

for day in range(1, 8):
    if hum1.live(day) == False:
        break
