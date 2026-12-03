import bcrypt
from pathlib import Path

USER_FILE = Path(__file__).parent / "DATA" / "users.txt"

def hash_password(password):
    password_bytes = password.encode('utf-8')
    generated_salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, generated_salt)
    return hashed.decode('utf-8')





def register_user(username, password):
    with open(USER_FILE, "a") as f:
        f.write(f"{username}:{hash_password(password)}\n")
    print(f"Registering user: {username} registered successfully.")

def is_valid_hash(password, hashed):
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def login_user(username, password):
    with open(USER_FILE, "r") as f:
        for line in f:
            stored_username, stored_hashed_password = line.strip().split(":")
            if stored_username == username:
                if is_valid_hash(password, stored_hashed_password):
                    print(f"Login successful for user: {username}")
                    return True
                else:
                    print("Invalid password.")
                    return False
        print("Username not found.")
        return False



if __name__ == "__main__":
    while True:
        choice = input("enter: (1) Register user, (2) login user, (3) exit: ")
        if choice == "1":
            username = input("Enter your username: ")
            password = input("Enter your password: ")
            register_user(username, password)
        elif choice == "2":
            registered_username = input("Enter your username: ")
            registered_password = input("Enter your password: ")
            login_user(registered_username, registered_password)
        elif choice == "3":
            print("Exiting the program.")
            break

