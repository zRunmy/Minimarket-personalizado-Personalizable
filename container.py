
from tkinter import *
import tkinter as tk
from ventas import Ventas
from inventario import Inventario
from cliente import Clientes
from pedidos import Pedidos
from provedor import Provedor
from informacion import Informacion
import sys
import os


class Container(tk.Frame):
    def __init__(self, padre, controlador):
        super().__init__(padre)
        self.controlador = controlador
        self.place(x=0, y=0, width=1110, height=650)
        self.widgets()
        self.frames = {}
        self.buttoms = []
        for i in (Ventas, Inventario, Clientes, Provedor, Informacion, Pedidos):
            frame = i(self)
            self.frames[i] = frame 
            frame.pack()
            frame.config(bg="#F5F7FA", highlightbackground="#010F20", highlightthickness=1)
            frame.place(x=0, y=40, width=1110, height=610)
        self.show_frame(Ventas) 
    
    
    def show_frame(self, container):
        frame = self.frames[container]
        frame.tkraise()
    
    def ventas(self):
        self.show_frame(Ventas)
    
    def Inventario(self):
        self.show_frame(Inventario)

    def Clientes(self):
        self.show_frame(Clientes)

    def Pedidos(self):
        self.show_frame(Pedidos)

    def Provedor(self):
        self.show_frame(Provedor)

    def Informacion(self):
        self.show_frame(Informacion)

            
    def widgets(self):
        frame2 = tk.Frame(self)
        frame2.place(x=0, y=0, width=1110, height=40)
        
        self.btn_ventas = Button(frame2, fg="#FFFFFF", text="Ventas", font ="HelveticaI 12", command=self.ventas, bg="#1976D2", relief="flat")
        self.btn_ventas.place(x=0, y=0, width=1110/6, height=40)
        
        self.btn_inventario = Button(frame2, fg="#FFFFFF", text="Inventario", font ="Helvetica 12", command=self.Inventario, bg="#1976D2", relief="flat")
        self.btn_inventario.place(x=1110/6, y=0, width  =1110/6, height=40)
            
        self.btn_clientes = Button(frame2, fg="#FFFFFF", text="Clientes", font ="Helvetica 12", command=self.Clientes, bg="#1976D2", relief="flat")
        self.btn_clientes.place(x=1110/6*2, y=0, width=1110/6, height=40)
        
        self.btn_pedidos = Button(frame2, fg="#FFFFFF", text="Pedidos", font ="Helvetica 12", command=self.Pedidos, bg="#1976D2", relief="flat")
        self.btn_pedidos.place(x=1110/6*3, y=0, width=1110/6, height=40)   
        
        self.btn_provedor = Button(frame2, fg="#FFFFFF", text="Proveedores", font ="Helvetica 12", command=self.Provedor, bg="#1976D2", relief="flat")  
        self.btn_provedor.place(x=1110/6*4, y=0, width=1110/6, height=40)

        self.btn_informacion = Button(frame2, fg="#FFFFFF", text="Información", font ="Helvetica 12", command=self.Informacion, bg="#1976D2", relief="flat")
        self.btn_informacion.place(x=1110/6*5, y=0, width=1110/6, height=40)
        
        self.buttons = [self.btn_ventas, self.btn_inventario, self.btn_clientes, self.btn_pedidos, self.btn_provedor, self.btn_informacion]   
        
    def ruta_recurso(ruta_relativa):
        
     #Obtiene la ruta absoluta para recursos, funciona en dev y para PyInstaller
        try:
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")

        return os.path.join(base_path, ruta_relativa)