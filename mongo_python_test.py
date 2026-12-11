from pymongo import MongoClient
from bson.objectid import ObjectId
from bson.errors import InvalidId
from datetime import datetime


client = MongoClient("mongodb://localhost:27017/")
db = client["CatFood"]

print("Welcome to the cat food rating application")

def print_commands():
    print("\t1) Add yourself as a proud cat owner")
    print("\t2) Update owner information, we all make mistakes...")
    print("\t3) Add the most amazing cat of the world")
    print("\t4) Check the list of foods available at the moment")
    print("\t5) Add a food that cats can dislike")
    print("\t6) Delete food, because why would you delete a cat?")
    print("\t7) Rate the food your cat likes or more likely dislikes")
    print("\t8) Has the taste gone from yay to nay? Update the review")
    print("\t9) Delete review (was the cat too harsh?)")
    print("\t10) Check the food ratings in order: from yay to nay")
    print("\t11) Ideas are endless, but let's exit here")

def check_not_empty(documents: list, message: str):
    if not documents:
        print(message)
        return False
    return True

def check_valid_id(collection, documents: list, document_name: str, field1: str):
    while True:
        try:
            document_id = input(f"Give the ID of the {document_name}: ")
            document = collection.find_one({"_id": ObjectId(document_id)})
            if document is None:
                print(f"{document_name} not found")
                continue
            return document
        except InvalidId:
            print("Invalid ID. Here is the list to help you out:")
            for doc in documents:
                print(f"ID: {doc['_id']}, {field1}: {doc[field1]}")

def add_owner():
    print("Provide your information")
    name = input("Name: ")
    email = input("Email: ")
    phone = input("Phone: ")
    owners_col = db["owners"]
    owner = {"name": name, "email": email, "phone": phone}
    x = owners_col.insert_one(owner)
    print(f"{name} has been added as a proud cat owner")
    print(f"Your ID is: {x.inserted_id}")

def update_owner():
    owners_col = db["owners"]
    owners = list(owners_col.find())
    if not check_not_empty(owners, "No owner has been added yet"):
        return

    owner = check_valid_id(owners_col, owners, "owner", "name")

    print("The owner you are updating is:")
    for key, value in owner.items():
        print(key , value)

    allowed_fields = ["name", "email", "phone"]
    while True:
        field = input("Pick a field to update: ")
        if field not in allowed_fields:
            print("We have field restrictions around here. Allowed fields are name, email or phone")
            continue
        break
    value = input("Give new value: ")
    owners_col.update_one({"_id": owner["_id"]}, {"$set": {field:value}})
    print(f"The owner has been updated. New value of {field} is {value}")

def add_cat():
    owners_col = db["owners"]
    owners = list(owners_col.find())
    if not check_not_empty(owners, "First add an owner for the furry friend"):
        return

    print("Provide the information of the most amazing cat")
    name = input("Name: ")
    owner = check_valid_id(owners_col, owners, "owner", "name")

    nicknames = input("Nicknames (divided by ,): ").split(",")
    nicknames = [name.strip() for name in nicknames]

    year = datetime.now().year
    while True:
        try:
            birth_year = int(input("Birth year: "))
            if birth_year > year:
                print("Cat should already be born")
                continue
            break
        except ValueError:
            print("Wrong input, give a valid year")

    breed = input("Breed: ")
    cats_col = db["cats"]
    cat = {"name": name, "owner_id": owner["_id"], "nicknames": nicknames, "birth_year": birth_year, "breed": breed}
    x = cats_col.insert_one(cat)
    print(f"{name}, the most amazing cat, has been added")
    print(f"The ID that belongs to them is: {x.inserted_id}")

def check_foods():
    foods_col = db["foods"]
    foods = list(foods_col.find())
    if not check_not_empty(foods, "No food has been added yet"):
        return

    for food in foods:
        print(f"ID: {food['_id']}, Name: {food['name']}, Brand: {food['brand']}, Type: {food['type']}")

def add_food():
    print("Provide the information of the food")
    name = input("Name: ")
    allowed_words = ["wet", "dry", "snack"]
    while True:
        food_type = input("Type (wet/dry/snack): ")
        if food_type not in allowed_words:
            print("We follow the instructions here (when read). Food type should be wet, dry or snack")
            continue
        break
    brand = input("Brand: ")
    while True:
        try:
            weights = input("Weight (g, divided by ,): ").split(",")
            weights = [float(weight.strip()) for weight in weights]
            break
        except ValueError:
            print("Wrong input. Try again with numbers.")
    flavours = input("Flavours(divided by ,): ").split(",")
    flavours = [flavour.strip() for flavour in flavours]

    foods_col = db["foods"]
    food = {"name": name, "type": food_type, "brand": brand, "weight": weights, "flavours": flavours}
    x = foods_col.insert_one(food)
    print(f"The following food has been added: {name}")
    print(f"The ID for future reference is: {x.inserted_id}")

def delete_food():
    foods_col = db["foods"]
    ratings_col = db["food_ratings"]
    foods = list(foods_col.find())
    if not check_not_empty(foods, "No food has been added yet"):
        return

    food = check_valid_id(foods_col, foods, "food", "name")

    ratings_col.delete_many({"food_id": food["_id"]})
    foods_col.delete_one({"_id": food["_id"]})
    print("Food deleted. Get the list of proof by pressing 4 next time")

def rate_food():
    ratings_col = db["food_ratings"]
    foods_col = db["foods"]
    cats_col = db["cats"]
    foods = list(foods_col.find())
    cats = list(cats_col.find())

    if not check_not_empty(foods, "No food has been added yet") or not check_not_empty(cats, "No cat has been added yet"):
        return

    print("!! Food ID helper !!")
    for food in foods:
        print(f"ID: {food['_id']}, name: {food['name']}, brand: {food['brand']}")
    print("!! Cat ID helper !!")
    for cat in cats:
        print(f"ID: {cat['_id']}, name: {cat['name']}")

    food = check_valid_id(foods_col, foods, "food", "name")
    cat = check_valid_id(cats_col, cats, "cat", "name")

    while True:
        try:
            rate = float(input("Rating (0-5): "))
            if rate < 0 or rate > 5:
                print("As I wrote: (0-5)")
                continue
            break
        except ValueError:
            print("I can still catch the small things (0-5)")

    while True:
        favourite = input("Is it a favourite? (yes/no) ").lower()
        if favourite == "yes":
            favourite = True
            break
        if favourite == "no":
            favourite = False
            break
        print("This is a yes or no question")

    rating = {"food_id": food["_id"], "cat_id": cat["_id"], "rating": rate, "favourite": favourite}
    x = ratings_col.insert_one(rating)
    print("Your rating has been added")
    print(f"Rating ID is: {x.inserted_id}")

def change_rating():
    ratings_col = db["food_ratings"]
    ratings = list(ratings_col.find())
    if not check_not_empty(ratings, "No rating has been added yet"):
        return

    rating = check_valid_id(ratings_col, ratings, "rating", "rating")

    allowed_fields = ["rating", "favourite"]
    while True:
        field = input("Pick a field to update (rating or favourite): ")
        if field not in allowed_fields:
            print("As I wrote rating or favourite")
            continue
        break

    if field == "rating":
        while True:
            try:
                value = float(input("Give new rating (0-5): "))
                if value < 0 or value > 5:
                    print("(Still watching...0-5)")
                    continue
                break
            except ValueError:
                print("Give a number.")
    else:
        while True:
            value = input("Favourite? (yes/no): ").lower()
            if value == "yes":
                value = True
                break
            if value == "no":
                value = False
                break
            print("This is still a yes or no question")

    ratings_col.update_one({"_id": rating["_id"]}, {"$set": {field:value}})
    print(f"The rating has been updated. New value of {field} is {value}")

def delete_rating():
    ratings_col = db["food_ratings"]
    ratings = list(ratings_col.find())
    if not check_not_empty(ratings, "No rating has been added yet"):
        return
   
    rating = check_valid_id(ratings_col, ratings, "rating", "rating")

    ratings_col.delete_one({"_id": rating["_id"]})
    print("Rating deleted! (Trust me on this one? Or press 10)")

def check_sorted_ratings():
    ratings_col = db["food_ratings"]
    cats_col = db["cats"]
    foods_col = db["foods"]
    sorted_ratings = list(ratings_col.find().sort("rating", -1))
    if not check_not_empty(sorted_ratings, "No rating has been added yet"):
        return

    for rating in sorted_ratings:
        cat = cats_col.find_one({"_id": rating["cat_id"]})
        food = foods_col.find_one({"_id": rating["food_id"]})
        print(f"Giver of the review: {cat['name']}, food: {food['name']}, rating: {rating['rating']}")

print_commands()
while True:
    command = input("Type in the command number: ")

    if command == "1":
        add_owner()
    elif command == "2":
        update_owner()
    elif command == "3":
        add_cat()
    elif command == "4":
        check_foods()
    elif command == "5":
        add_food()
    elif command == "6":
        delete_food()
    elif command == "7":
        rate_food()
    elif command == "8":
        change_rating()
    elif command == "9":
        delete_rating()
    elif command == "10":
        check_sorted_ratings()
    elif command == "11":
        break
    else:
        print("I don't know that command")

print("Goodbye!")