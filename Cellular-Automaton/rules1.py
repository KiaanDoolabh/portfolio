import json
import os

def load_rules():
    #Ask user for name of their rule files

    name = input("Enter rules file name (without the.json): ").strip()
    filename = os.path.join("rules", name + ".json")
    try:
        #Open file and load data
        with open(filename, "r") as file:
            data = json.load(file)
        #Initiate birth and survival rules from file
        birth_rules = data.get("birth", [3])
        survival_rules = data.get("survive", [2,3])

        validate_rules(birth_rules, survival_rules)
        return birth_rules, survival_rules
    
    except FileNotFoundError:
        print("File not found, Conway's game of life rules")
        return [3], [2,3]
    except json.JSONDecodeError:
        print("Invalid JSON format, using Conway's rules")
        return [3], [2,3]
#Function to ensure rules are valid
def validate_rules(birth, survive):
    for n in birth +survive:
        if n < 0 or n > 8:
            raise ValueError("Rules for survive/birth should be 0-8")




        
