
import sqlite3
import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox

if getattr(sys, 'frozen', False):
    DIR_BASE = os.path.dirname(sys.executable)
else:
    DIR_BASE = os.path.dirname(os.path.abspath(__file__))

db_name = os.path.join(DIR_BASE, "database.db")

class Clientes(tk.Frame):

    db_name = os.path.join(DIR_BASE, "database.db")

    def __init__(self, padre):
        super().__init__(padre)
        self.con = sqlite3.connect(self.db_name)
        self.cur = self.con.cursor()
        self.cliente_seleccionado_id = None

        self.crear_tabla()
        self.widgets()
        self.cargar_clientes()

    def crear_tabla(self):
        
        try:
            self.cur.execute("""
                CREATE TABLE IF NOT EXISTS clientes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    telefono TEXT,
                    direccion TEXT,
                    cedula TEXT,
                    correo TEXT
                )
            """)
            self.con.commit()

            self.cur.execute("PRAGMA table_info(clientes)")
            columnas_existentes = [col[1] for col in self.cur.fetchall()]
            if "correo" not in columnas_existentes:
                self.cur.execute("ALTER TABLE clientes ADD COLUMN correo TEXT")
                self.con.commit()
        except sqlite3.Error as e:
            print("Error al crear tabla clientes:", e)

    def widgets(self):
        
        lblframe_buscar = tk.LabelFrame(self, text="Buscar", font="Helvetica 14", bg="#D6DBDF", fg="#212121")
        lblframe_buscar.place(x=10, y=10, width=280, height=80)

        self.combo_buscar = ttk.Combobox(lblframe_buscar, font="Helvetica 12")
        self.combo_buscar.place(x=10, y=10, width=250, height=30)
        self.combo_buscar.bind("<KeyRelease>", self.filtrar_clientes)
        self.combo_buscar.bind("<<ComboboxSelected>>", self.filtrar_clientes)

        lblframe_botones = tk.LabelFrame(self, bg="#1976D2", text="Opciones", font="Helvetica 14", fg="white")
        lblframe_botones.place(x=10, y=95, width=280, height=290)

        btn1 = tk.Button(lblframe_botones, text="Agregar", font="Helvetica 12", command=self.agregar_cliente)
        btn1.place(x=40, y=20, width=180, height=40)

        btn2 = tk.Button(lblframe_botones, text="Editar", font="Helvetica 12", command=self.editar_cliente)
        btn2.place(x=40, y=80, width=180, height=40)

        btn3 = tk.Button(lblframe_botones, text="Eliminar", font="Helvetica 12", command=self.eliminar_cliente)
        btn3.place(x=40, y=140, width=180, height=40)

        lblframe_lista = tk.LabelFrame(self, text="Clientes", font="Helvetica 14", bg="#42A5F5", fg="#212121")
        lblframe_lista.place(x=300, y=10, width=700, height=500)

        treeframe = tk.Frame(lblframe_lista, bg="white")
        treeframe.place(x=10, y=10, width=675, height=460)

        scrol_y = ttk.Scrollbar(treeframe, orient="vertical")
        self.tre = ttk.Treeview(
            treeframe,
            columns=("ID", "Nombre", "Teléfono", "Dirección", "Cédula", "Correo"),
            show="headings",
            yscrollcommand=scrol_y.set
        )
        scrol_y.config(command=self.tre.yview)
        scrol_y.pack(side="right", fill="y")
        self.tre.pack(expand=True, fill="both")

        columnas = [("ID", 40), ("Nombre", 130), ("Teléfono", 90), ("Dirección", 140), ("Cédula", 90), ("Correo", 140)]
        for col, ancho in columnas:
            self.tre.heading(col, text=col)
            self.tre.column(col, width=ancho, anchor="center")

        self.tre.bind("<<TreeviewSelect>>", self.on_tree_select)


    def clientes_combobox(self):
        try:
            self.cur.execute("SELECT nombre FROM clientes")
            self.combo_buscar['values'] = [row[0] for row in self.cur.fetchall()]
        except sqlite3.Error as e:
            print("Error al cargar combobox de clientes:", e)

    def cargar_clientes(self, filtro=None):
        for fila in self.tre.get_children():
            self.tre.delete(fila)

        query = "SELECT id, nombre, telefono, direccion, cedula, correo FROM clientes"
        params = []

        if filtro:
            query += " WHERE nombre LIKE ?"
            params.append(f"%{filtro}%")

        try:
            self.cur.execute(query, params)
            clientes = self.cur.fetchall()
        except sqlite3.Error as e:
            clientes = []
            print("Error al cargar clientes:", e)

        for cliente in clientes:
            self.tre.insert("", "end", values=cliente)

        self.clientes_combobox()

    def filtrar_clientes(self, event=None):
        texto = self.combo_buscar.get().strip()
        self.cargar_clientes(filtro=texto if texto else None)

    def on_tree_select(self, event=None):
        seleccion = self.tre.selection()
        if seleccion:
            valores = self.tre.item(seleccion[0])["values"]
            self.cliente_seleccionado_id = valores[0]
        else:
            self.cliente_seleccionado_id = None

    def agregar_cliente(self):
        top = tk.Toplevel(self)
        top.title("Agregar Cliente")
        top.geometry("400x340+250+100")
        top.config(bg="#42A5F5")
        top.resizable(False, False)

        top.transient(self.master)
        top.grab_set()
        top.focus_set()
        top.lift()

        tk.Label(top, text="Nombre:", font="Helvetica 12", bg="#D6DBDF").place(x=20, y=20, width=100, height=25)
        entry_nombre = ttk.Entry(top, font="Helvetica 12")
        entry_nombre.place(x=130, y=20, width=230, height=30)

        tk.Label(top, text="Teléfono:", font="Helvetica 12", bg="#D6DBDF").place(x=20, y=60, width=100, height=25)
        entry_telefono = ttk.Entry(top, font="Helvetica 12")
        entry_telefono.place(x=130, y=60, width=230, height=30)

        tk.Label(top, text="Dirección:", font="Helvetica 12", bg="#D6DBDF").place(x=20, y=100, width=100, height=25)
        entry_direccion = ttk.Entry(top, font="Helvetica 12")
        entry_direccion.place(x=130, y=100, width=230, height=30)

        tk.Label(top, text="Cédula:", font="Helvetica 12", bg="#D6DBDF").place(x=20, y=140, width=100, height=25)
        entry_cedula = ttk.Entry(top, font="Helvetica 12")
        entry_cedula.place(x=130, y=140, width=230, height=30)

        tk.Label(top, text="Correo:", font="Helvetica 12", bg="#D6DBDF").place(x=20, y=180, width=100, height=25)
        entry_correo = ttk.Entry(top, font="Helvetica 12")
        entry_correo.place(x=130, y=180, width=230, height=30)

        def guardar():
            nombre = entry_nombre.get().strip()
            telefono = entry_telefono.get().strip()
            direccion = entry_direccion.get().strip()
            cedula = entry_cedula.get().strip()
            correo = entry_correo.get().strip()

            if not nombre:
                messagebox.showerror("Error", "El nombre es obligatorio")
                return

            try:
                self.cur.execute(
                    "INSERT INTO clientes(nombre, telefono, direccion, cedula, correo) VALUES (?, ?, ?, ?, ?)",
                    (nombre, telefono, direccion, cedula, correo)
                )
                self.con.commit()
                messagebox.showinfo("Éxito", "Cliente agregado correctamente")
                top.destroy()
                self.cargar_clientes()
            except sqlite3.Error as e:
                print("Error al guardar cliente:", e)
                messagebox.showerror("Error", "Error al agregar el cliente")

        tk.Button(top, text="Guardar", font="Helvetica 12", command=guardar).place(x=50, y=240, width=130, height=40)
        tk.Button(top, text="Cancelar", font="Helvetica 12", command=top.destroy).place(x=210, y=240, width=130, height=40)

    def editar_cliente(self):
        if self.cliente_seleccionado_id is None:
            messagebox.showwarning("Atención", "Seleccione un cliente de la lista para editar")
            return

        self.cur.execute(
            "SELECT nombre, telefono, direccion, cedula, correo FROM clientes WHERE id=?",
            (self.cliente_seleccionado_id,)
        )
        resultado = self.cur.fetchone()

        if resultado is None:
            messagebox.showerror("Error", "No se encontró el cliente seleccionado")
            return

        nombre_db, telefono_db, direccion_db, cedula_db, correo_db = resultado

        top = tk.Toplevel(self)
        top.title("Editar Cliente")
        top.geometry("400x340+250+100")
        top.config(bg="#42A5F5")
        top.resizable(False, False)

        top.transient(self.master)
        top.grab_set()
        top.focus_set()
        top.lift()

        tk.Label(top, text="Nombre:", font="Helvetica 12", bg="#D6DBDF").place(x=20, y=20, width=100, height=25)
        entry_nombre = ttk.Entry(top, font="Helvetica 12")
        entry_nombre.insert(0, nombre_db)
        entry_nombre.place(x=130, y=20, width=230, height=30)

        tk.Label(top, text="Teléfono:", font="Helvetica 12", bg="#D6DBDF").place(x=20, y=60, width=100, height=25)
        entry_telefono = ttk.Entry(top, font="Helvetica 12")
        entry_telefono.insert(0, telefono_db or "")
        entry_telefono.place(x=130, y=60, width=230, height=30)

        tk.Label(top, text="Dirección:", font="Helvetica 12", bg="#D6DBDF").place(x=20, y=100, width=100, height=25)
        entry_direccion = ttk.Entry(top, font="Helvetica 12")
        entry_direccion.insert(0, direccion_db or "")
        entry_direccion.place(x=130, y=100, width=230, height=30)

        tk.Label(top, text="Cédula:", font="Helvetica 12", bg="#D6DBDF").place(x=20, y=140, width=100, height=25)
        entry_cedula = ttk.Entry(top, font="Helvetica 12")
        entry_cedula.insert(0, cedula_db or "")
        entry_cedula.place(x=130, y=140, width=230, height=30)

        tk.Label(top, text="Correo:", font="Helvetica 12", bg="#D6DBDF").place(x=20, y=180, width=100, height=25)
        entry_correo = ttk.Entry(top, font="Helvetica 12")
        entry_correo.insert(0, correo_db or "")
        entry_correo.place(x=130, y=180, width=230, height=30)

        def guardar_cambios():
            nombre = entry_nombre.get().strip()
            telefono = entry_telefono.get().strip()
            direccion = entry_direccion.get().strip()
            cedula = entry_cedula.get().strip()
            correo = entry_correo.get().strip()

            if not nombre:
                messagebox.showerror("Error", "El nombre es obligatorio")
                return

            try:
                self.cur.execute(
                    "UPDATE clientes SET nombre=?, telefono=?, direccion=?, cedula=?, correo=? WHERE id=?",
                    (nombre, telefono, direccion, cedula, correo, self.cliente_seleccionado_id)
                )
                self.con.commit()
                messagebox.showinfo("Éxito", "Cliente actualizado correctamente")
                top.destroy()
                self.cargar_clientes()
            except sqlite3.Error as e:
                print("Error al actualizar cliente:", e)
                messagebox.showerror("Error", "Error al editar el cliente")

        tk.Button(top, text="Guardar", font="Helvetica 12", command=guardar_cambios).place(x=50, y=240, width=130, height=40)
        tk.Button(top, text="Cancelar", font="Helvetica 12", command=top.destroy).place(x=210, y=240, width=130, height=40)

    def eliminar_cliente(self):
        if self.cliente_seleccionado_id is None:
            messagebox.showwarning("Atención", "Seleccione un cliente de la lista para eliminar")
            return

        confirmar = messagebox.askyesno("Confirmar", "¿Seguro que desea eliminar este cliente?")
        if not confirmar:
            return

        try:
            self.cur.execute("DELETE FROM clientes WHERE id=?", (self.cliente_seleccionado_id,))
            self.con.commit()
            messagebox.showinfo("Éxito", "Cliente eliminado correctamente")
            self.cliente_seleccionado_id = None
            self.cargar_clientes()
        except sqlite3.Error as e:
            print("Error al eliminar cliente:", e)
            messagebox.showerror("Error", "Error al eliminar el cliente")