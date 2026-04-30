dogs = ["Sheru", "Lara", "Kushi"]

for dog in dogs:
    print(dog, "ko roti mili!")

for i in range(1, 11):
    print(i, "roti di!")
def roti_do(naam):
    print(naam, "ko roti mili! 🍞")

roti_do("Sheru")
roti_do("Lara")
roti_do("Kushi")
roti_do("Manas")
dogs = ["Sheru", "Lara", "Kushi", "aur baaki 7 naam"]

def roti_do(naam):
    print(naam, "ko roti mili! 🍞")

for dog in dogs:
    roti_do(dog)
    dog = {
    "naam": "Sheru",
    "breed": "Golden Retriever",
    "age": 5
}

print(dog["naam"])
print(dog["breed"])
print(dog["age"])
dogs = [
    {"naam": "Sheru", "breed": "Golden Retriever", "age": 5},
    {"naam": "Lara", "breed": "Labrador", "age": 3},
    {"naam": "Kushi", "breed": "Mixed", "age": 1}
]

for dog in dogs:
    print(dog["naam"], "-", dog["breed"], "- Age:", dog["age"])
    dogs = [
    {"naam": "Sheru", "breed": "Golden Retriever", "age": 5, "health": "Good"},
    {"naam": "Lara", "breed": "Labrador", "age": 3, "health": "Good"},
    {"naam": "Kushi", "breed": "Mixed", "age": 1, "health": "Good"}
]

def health_check(dog):
    print("-------------------")
    print("Naam:", dog["naam"])
    print("Breed:", dog["breed"])
    print("Age:", dog["age"])
    print("Health:", dog["health"])

for dog in dogs:
    health_check(dog)