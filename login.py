#imports
import hashlib 
import tkinter as tk
import uuid
from tkinter import messagebox

#functions
#function to hash the password using SHA-256
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

#function to check if the user already exists in the account.txt file
def check_exist_user(username):
    try:
        with open("account.txt", "r") as f: # open the account.txt file in read mode
            for line in f:
                stored_username = line.strip().split(",")[0] # get the username from the line, index 0
                if stored_username == username:
                    return True
    except FileNotFoundError:
        pass
    return False

#function to validate the username and password
def validation(username, password):
    if not username or not password:
        messagebox.showerror("Error", "Username or password cannot be empty.")
        return False
    if " " in username or " " in password:
        messagebox.showerror("Error", "Username or password cannot contain spaces.")
        return False
    if "," in username or "," in password:
        messagebox.showerror("Error", "Username or password cannot contain commas.")
        return False
    return True

#funtion to store the account information in the account.txt file
def store_acc(username, password, UUID):
    hashed_password = hash_password(password)
    with open("account.txt", "a") as f:
        f.write(f"{username},{hashed_password},{UUID}\n")

#function to register a new user
def register():
    username = entry_username.get()
    password = entry_password.get()
    confirm_password = entry_confirm_password.get()

    if not validation(username, password):
        return

    if password != confirm_password:
        messagebox.showerror("Error", "Passwords do not match.")
        return

    if check_exist_user(username):
        messagebox.showerror("Error", "Account already exists.")
        return
    UUID = str(uuid.uuid4())
    store_acc(username,password,UUID)
    messagebox.showinfo("Success", "Account created successfully.")

#function to login a user
def login():
    global logged
    username = entry_username.get()
    password = entry_password.get()
    hashed_password = hash_password(password)

    try:
        with open("account.txt", "r") as f:
            for line in f:
                stored_username, stored_password = line.strip().split(",")[:2]
                if stored_username == username and stored_password == hashed_password:
                    messagebox.showinfo("Success", "Login successful.")
                    print("Login result: True")
                    logged = True
                    root.destroy() # get rid of the GUI
                    root.quit()    #exit the main loop
                    return True
    except FileNotFoundError:
        pass

    messagebox.showerror("Error", "Invalid username or password.")
    print("Login result: False")
    logged = False
    return False

#main program
# Create the GUI
def log_reg_main():
    global entry_username, entry_password, entry_confirm_password,logged,root #allowing other functions to access the functions
    logged= False
    root = tk.Tk()
    root.title("Login/Register")
    tk.Label(root,text="username").grid(row=0, column=0, padx=10, pady=10)
    tk.Label(root,text="password").grid(row=1, column=0, padx=10, pady=10)
    tk.Label(root,text="confirm password").grid(row=2, column=0, padx=10, pady=10)

    entry_username = tk.Entry(root)
    entry_password = tk.Entry(root, show="*")
    entry_confirm_password = tk.Entry(root, show="*")

    entry_username.grid(row=0, column=1, padx=10, pady=10)
    entry_password.grid(row=1, column=1, padx=10, pady=10)
    entry_confirm_password.grid(row=2, column=1, padx=10, pady=10)

    button = tk.Button(root, text="register", width=25, command=register)
    button.grid(row=3, column=0, columnspan=2, pady=10)
    button = tk.Button(root, text="login", width=25, command=login)
    button.grid(row=4, column=0, columnspan=2, pady=10)
    root.mainloop()
    return logged
