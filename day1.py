while True:
    a = int(input("Pehla number: "))
    b = int(input("Doosra number: "))
    op = input("Operation? (+, -, *, /): ")

    if op == "+":
        print("Answer:", a + b)
    elif op == "-":
        print("Answer:", a - b)
    elif op == "*":
        print("Answer:", a * b)
    elif op == "/":
        print("Answer:", a / b)
    else:
        print("Galat operation bhai!")

    again = input("Aur calculate karna hai? (y/n): ")
    if again == "n":
        print("Calculator band ho raha hai!")
        break
    dogs = ["Sheru", "Lara", "Kushi"]

for dog in dogs:
    print(dog, "ko roti mili!")