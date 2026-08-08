
from tkinter import*
from tkinter import ttk
from container import Container
from login import Registro
from login import Login
import sys
import os

class Manager(Tk):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.title("Mini Mrket v0.1")
        self.geometry("1110x650+120+20")
        self.resizable(False, False)
        
        self.container = Frame(self)
        self.container.pack(side=TOP, fill=BOTH, expand=True)
        self.container.configure(bg="#F5F7FA")

        self.frames = {}
        for i in (Login, Registro, Container):
            frame = i (self.container, self)
            self.frames[i] = frame
    
        self.show_frame(Login)
        
        self.style = ttk.Style()
        self.style.theme_use("clam")

    def show_frame(self, container):
        frame = self.frames[container]
        frame.tkraise()

def main():
    app = Manager()
    app.mainloop()

if __name__ == "__main__": 
    main()