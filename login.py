
import sys
import os
from tkinter import *
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from container import Container

if getattr(sys, 'frozen', False):
    DIR_BASE = os.path.dirname(sys.executable)
else:
    DIR_BASE = os.path.dirname(os.path.abspath(__file__))
    
class Login(tk.Frame):

    db_name = os.path.join(DIR_BASE, "database.db")

    def __init__(self, padre, controlador):
        super().__init__(padre)
        self.pack()
        self.place(x=0, y=0, width=1110, height=650)
        self.controlador = controlador
        self.crear_tabla_usuarios()
        self.widgets()

    def crear_tabla_usuarios(self):
        try:
            with sqlite3.connect(self.db_name) as conexion:
                cursor = conexion.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS usuarios (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT NOT NULL,
                        password TEXT NOT NULL
                    )
                """)
                conexion.commit()
        except sqlite3.Error as e:
            messagebox.showerror(title="Error", message="No se pudo crear la tabla de usuarios: {}".format(e))
        
    def validacion(self, username, password):
        return len(username) > 0 and len(password) > 0
    
    def login(self):
        username = self.username.get()
        password = self.password.get()
        
        if self.validacion(username, password):
            consulta = "SELECT * FROM usuarios WHERE username = ? AND password = ?"
            parametros = (username, password)
            
            try:
                
                with sqlite3.connect(self.db_name) as conexion:
                    cursor = conexion.cursor()
                    cursor.execute(consulta, parametros)
                    resultado = cursor.fetchall()
                    if resultado:
                        self.control1()
                        
                    else:
                       self.username.delete(0, tk.END)
                       self.password.delete(0, tk.END)
                       messagebox.showerror(title="Error", message="Usuario o contraseña incorrectos")
            except sqlite3.Error as e:
                messagebox.showerror(title="Error", message="No se conecto a la base de datos:{}".format(e))
    
        else:
            messagebox.showerror(title="Error", message="Por favor, complete todos los campos")

    def control1(self):
        self.controlador.show_frame(Container)
    
    def control2(self):
        self.controlador.show_frame(Registro)
        
 
    def widgets(self):
        fondo = tk.Frame(self, bg="#B2B3D8")
        fondo.pack()
        fondo.place(x=0, y=0, width=1110, height=650)
    
        self.bg_image = Image.open(os.path.join(DIR_BASE, "Imagenes", "Fondo.png"))
        self.bg_image = self.bg_image.resize((1110,650))
        self.bg_image = ImageTk.PhotoImage(self.bg_image)
        self.bg_label = ttk.Label(fondo, image=self.bg_image)
        self.bg_label.place(x=0, y=0, width=1110, height=650)

        frame1 = tk.Frame(self, bg="#C1C0F0", highlightbackground="Grey")
        frame1.place(x=550, y=70, width=400, height=560)
        
        self.logo_image = Image.open(os.path.join(DIR_BASE, "Imagenes", "logo.png"))
        self.logo_image = self.logo_image.resize((400,200))
        self.logo_image = ImageTk.PhotoImage(self.logo_image)
        self.logo_label = ttk.Label(frame1, image=self.logo_image, background="#C1C0F0")
        self.logo_label.place(x=0, y=0, width=400, height=200)

        user = ttk.Label(frame1, text="Nombre de Usuario", font=("Helvetica", 14), background="#C1C0F0", foreground="white")
        user.place(x=50, y=160)
        self.username = ttk.Entry(frame1, font=("Helvetica", 14))
        self.username.place(x=50, y=190, width=300, height=30)
        
        password = ttk.Label(frame1, text="Contraseña", font=("Helvetica", 14), background="#C1C0F0", foreground="white")
        password.place(x=50, y=220)
        self.password = ttk.Entry(frame1, font=("Helvetica", 14), show="*")
        self.password.place(x=50, y=250, width=300, height=30)

        btn1 = tk.Button(frame1, text="Iniciar Sesión", font=("Helvetica", 14), command=self.login)
        btn1.place(x=50, y=300, width=300, height=40)
        
        btn2 = tk.Button(frame1, text="Registrarse", font=("Helvetica", 14), command=self.control2)
        btn2.place(x=50, y=350, width=300, height=40)
    def ruta_recurso(ruta_relativa):
        
     #Obtiene la ruta absoluta para recursos, funciona en dev y para PyInstaller
        try:
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")

        return os.path.join(base_path, ruta_relativa)

class Registro(tk.Frame):
    
    db_name = os.path.join(DIR_BASE, "database.db")
    def __init__(self, padre, controlador):
        super().__init__(padre)
        self.pack()
        self.place(x=0, y=0, width=1110, height=650)
        self.controlador = controlador
        self.widgets()
        
    def validacion(self, username, password):
        return len(username) > 0 and len(password) > 0
        
    def eje_consulta(self, consulta, parametros=()):
        try:
            with sqlite3.connect(self.db_name) as conexion:
                cursor = conexion.cursor()
                cursor.execute(consulta, parametros)
                return cursor.fetchall()
            
        except sqlite3.Error as e:
            messagebox.showerror(title="Error", message="No se ejecuto la consulta:{}".format(e))

    def registro(self):
        user = self.username.get()
        key = self.key.get()
        password = self.password.get()
        
        if self.validacion(user, password):
            if len(password) < 6:
                messagebox.showinfo(title="Error", message="Contraseña demasiado corta")
                self.username.delete(0, 'end')
                self.password.delete(0, 'end')
                
            else:
                if key == "1234":
                    consulta = "INSERT INTO usuarios VALUES (?, ?, ?)"
                    parametros = (None, user, password)
                    self.eje_consulta(consulta, parametros)
                    self.control1()
                else:
                      messagebox.showinfo(title="Registro", message=("Error al ingresar el codigo de registro"))              
        
        else:
            messagebox.showinfo(title="Error", message="Por favor, complete todos los campos")
    
    def control1(self):
        self.controlador.show_frame(Container)    
    
    def control2(self):
        self.controlador.show_frame(Login)
                    
    def widgets(self):
        fondo = tk.Frame(self, bg="#B2B3D8")
        fondo.pack()
        fondo.place(x=0, y=0, width=1110, height=650)
    
        self.bg_image = Image.open(os.path.join(DIR_BASE, "Imagenes", "Fondo.png"))
        self.bg_image = self.bg_image.resize((1110,650))
        self.bg_image = ImageTk.PhotoImage(self.bg_image)
        self.bg_label = ttk.Label(fondo, image=self.bg_image)
        self.bg_label.place(x=0, y=0, width=1110, height=650)

        frame1 = tk.Frame(self, bg="#C1C0F0", highlightbackground="Grey")
        frame1.place(x=550, y=10, width=400, height=630)
        
        self.logo_image = Image.open(os.path.join(DIR_BASE, "Imagenes", "logo.png"))
        self.logo_image = self.logo_image.resize((400,200))
        self.logo_image = ImageTk.PhotoImage(self.logo_image)
        self.logo_label = ttk.Label(frame1, image=self.logo_image, background="#C1C0F0")
        self.logo_label.place(x=0, y=0, width=400, height=200)

        user = ttk.Label(frame1, text="Nombre de Usuario", font=("Helvetica", 14), background="#C1C0F0", foreground="white")
        user.place(x=50, y=160)
        self.username = ttk.Entry(frame1, font=("Helvetica", 14))
        self.username.place(x=50, y=190, width=300, height=30)
        
        key = ttk.Label(frame1, text="Código de registro", font=("Helvetica", 14), background="#C1C0F0", foreground="white")
        key.place(x=50, y=220)
        self.key = ttk.Entry(frame1, font=("Helvetica", 14))
        self.key.place(x=50, y=250, width=300, height=30)

        password = ttk.Label(frame1, text="Contraseña", font=("Helvetica", 14), background="#C1C0F0", foreground="white")
        password.place(x=50, y=280)
        self.password = ttk.Entry(frame1, font=("Helvetica", 14), show="*")
        self.password.place(x=50, y=310, width=300, height=30)

        btn3 = tk.Button(frame1, text="Registrar", font=("Helvetica", 14), command=self.registro)
        btn3.place(x=50, y=380, width=300, height=40)
        
        btn4 = tk.Button(frame1, text="Regresar", font=("Helvetica", 14), command=self.control2)
        btn4.place(x=50, y=430, width=300, height=40)
 
    def ruta_recurso(ruta_relativa):
        
     #Obtiene la ruta absoluta para recursos, funciona en dev y para PyInstaller
        try:
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")

        return os.path.join(base_path, ruta_relativa)