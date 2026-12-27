import tkinter as tk
from Database import DatabaseFacade
from ApplicationLogic import ApplicationLogicFacade
from UserInterface import UserInterfaceFacade

if __name__ == "__main__":
    root = tk.Tk()
    database = DatabaseFacade()
    try:
        UserInterfaceFacade(root, ApplicationLogicFacade(database))
        root.mainloop()
    finally:
        database.closeConnection()
