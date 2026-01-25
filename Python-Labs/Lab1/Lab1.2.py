import math

print("This is a quadratic formula calculator, please input values")
a = float(input("Enter a= : "))
b = float(input("Enter b= : "))
c = float(input("Enter c= : "))
root_1 = (-b + math.sqrt((b**2) - 4 * a * c)) / (2 * a)
root_2 = (-b - math.sqrt((b**2) - 4 * a * c)) / (2 * a)
print("Root 1: ", root_1)
print("Root 2: ", root_2)
