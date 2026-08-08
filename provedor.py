
import os
import sys
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

if getattr(sys, 'frozen', False):
    DIR_BASE = os.path.dirname(sys.executable)
else:
    DIR_BASE = os.path.dirname(os.path.abspath(__file__))

db_name = os.path.join(DIR_BASE, "database.db")

class Provedor(tk.Frame):

    db_name = os.path.join(DIR_BASE, "database.db")

    def __init__(self, padre):
        super().__init__(padre)
        self.config(bg="#F5F5F5")
        self.crear_tabla_proveedores()
        self.widgets()
        self.cargar_registros()

    def crear_tabla_proveedores(self):
        try:
            con = sqlite3.connect(self.db_name)
            cursor = con.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS proveedores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    empresa TEXT NOT NULL,
                    contacto TEXT NOT NULL,
                    telefono NUMERIC,
                    direccion TEXT,
                    correo TEXT
                )
            """)
            con.commit()
            con.close()
        except sqlite3.Error as e:
            messagebox.showerror("Error de Base de Datos", f"Error al inicializar la tabla de proveedores: {e}")

    def widgets(self):
        title_frame = tk.Frame(self, bg="#1F2937", height=50)
        title_frame.pack(fill=tk.X, side=tk.TOP)
        title_label = tk.Label(title_frame, text="MÓDULO DE PROVEEDORES", font=("Sans", 16, "bold"), fg="white", bg="#1F2937")
        title_label.pack(pady=10)

        main_container = tk.Frame(self, bg="#F5F5F5")
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        form_frame = tk.LabelFrame(main_container, text=" Datos del Proveedor ", font=("Sans", 12, "bold"), bg="#A6D2FE", fg="#1F2937", padx=15, pady=15)
        form_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        tk.Label(form_frame, text="Empresa / Razón Social:", font=("Sans", 10, "bold"), bg="#A6D2FE").grid(row=0, column=0, sticky="w", pady=5)
        self.entry_empresa = tk.Entry(form_frame, font=("Sans", 11), width=25)
        self.entry_empresa.grid(row=1, column=0, pady=(0, 10), sticky="w")

        tk.Label(form_frame, text="Contacto Persona:", font=("Sans", 10, "bold"), bg="#A6D2FE").grid(row=2, column=0, sticky="w", pady=5)
        self.entry_contacto = tk.Entry(form_frame, font=("Sans", 11), width=25)
        self.entry_contacto.grid(row=3, column=0, pady=(0, 10), sticky="w")

        tk.Label(form_frame, text="Teléfono:", font=("Sans", 10, "bold"), bg="#A6D2FE").grid(row=4, column=0, sticky="w", pady=5)
        self.entry_telefono = tk.Entry(form_frame, font=("Sans", 11), width=25)
        self.entry_telefono.grid(row=5, column=0, pady=(0, 10), sticky="w")

        tk.Label(form_frame, text="Dirección:", font=("Sans", 10, "bold"), bg="#A6D2FE").grid(row=6, column=0, sticky="w", pady=5)
        self.entry_direccion = tk.Entry(form_frame, font=("Sans", 11), width=25)
        self.entry_direccion.grid(row=7, column=0, pady=(0, 10), sticky="w")

        tk.Label(form_frame, text="Correo Electrónico:", font=("Sans", 10, "bold"), bg="#A6D2FE").grid(row=8, column=0, sticky="w", pady=5)
        self.entry_correo = tk.Entry(form_frame, font=("Sans", 11), width=25)
        self.entry_correo.grid(row=9, column=0, pady=(0, 15), sticky="w")

        btn_frame = tk.Frame(form_frame, bg="#A6D2FE")
        btn_frame.grid(row=10, column=0, sticky="we", pady=10)
        
        btn_registrar = tk.Button(btn_frame, text="Registrar", font=("Sans", 10, "bold"), bg="#10B981", fg="white", cursor="hand2", command=self.registrar)
        btn_registrar.pack(fill=tk.X, pady=3)

        btn_modificar = tk.Button(btn_frame, text="Modificar", font=("Sans", 10, "bold"), bg="#F59E0B", fg="white", cursor="hand2", command=self.modificar)
        btn_modificar.pack(fill=tk.X, pady=3)

        btn_eliminar = tk.Button(btn_frame, text="Eliminar", font=("Sans", 10, "bold"), bg="#EF4444", fg="white", cursor="hand2", command=self.eliminar)
        btn_eliminar.pack(fill=tk.X, pady=3)

        btn_limpiar = tk.Button(btn_frame, text="Limpiar Campos", font=("Sans", 10), bg="#6B7280", fg="white", cursor="hand2", command=self.limpiar_campos)
        btn_limpiar.pack(fill=tk.X, pady=3)

        table_frame = tk.Frame(main_container, bg="#F5F5F5")
        table_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        columns = ("id", "empresa", "contacto", "telefono", "direccion", "correo")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        self.tree.heading("id", text="ID")
        self.tree.heading("empresa", text="Empresa")
        self.tree.heading("contacto", text="Contacto")
        self.tree.heading("telefono", text="Teléfono")
        self.tree.heading("direccion", text="Dirección")
        self.tree.heading("correo", text="Correo")

        self.tree.column("id", width=40, anchor="center")
        self.tree.column("empresa", width=130)
        self.tree.column("contacto", width=120)
        self.tree.column("telefono", width=100)
        self.tree.column("direccion", width=130)
        self.tree.column("correo", width=140)

        scrollbar_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar_y.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)

    def validar_campos(self):
        if (not self.entry_empresa.get().strip() or 
            not self.entry_contacto.get().strip() or 
            not self.entry_telefono.get().strip()):
            messagebox.showerror("Error", "Los campos Empresa, Contacto y Teléfono son requeridos.")
            return False
        return True

    def registrar(self):
        if not self.validar_campos():
            return
        
        empresa = self.entry_empresa.get().strip()
        contacto = self.entry_contacto.get().strip()
        telefono = self.entry_telefono.get().strip()
        direccion = self.entry_direccion.get().strip()
        correo = self.entry_correo.get().strip()

        try:
            con = sqlite3.connect(self.db_name)
            cursor = con.cursor()
            cursor.execute("""
                INSERT INTO proveedores (empresa, contacto, telefono, direccion, correo)
                VALUES (?, ?, ?, ?, ?)
            """, (empresa, contacto, telefono, direccion, correo))
            con.commit()
            con.close()

            messagebox.showinfo("Éxito", "Proveedor registrado correctamente.")
            self.limpiar_view()
            self.cargar_registros()
            self.limpiar_campos()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo registrar el proveedor: {e}")

    def cargar_registros(self):
        try:
            con = sqlite3.connect(self.db_name)
            cursor = con.cursor()
            cursor.execute("SELECT * FROM proveedores")
            rows = cursor.fetchall()

            for row in rows:
                self.tree.insert("", "end", values=row)
            con.close()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudieron cargar los proveedores: {e}")

    def limpiar_view(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def limpiar_campos(self):
        self.entry_empresa.delete(0, tk.END)
        self.entry_contacto.delete(0, tk.END)
        self.entry_telefono.delete(0, tk.END)
        self.entry_direccion.delete(0, tk.END)
        self.entry_correo.delete(0, tk.END)

    def modificar(self):
        if not self.tree.selection():
            messagebox.showerror("Error", "Por favor seleccione un proveedor de la tabla para modificar.")
            return

        tree_select = self.tree.selection()[0]
        id_prov = self.tree.item(tree_select)["values"][0]
        empresa_act = self.tree.item(tree_select)["values"][1]
        contacto_act = self.tree.item(tree_select)["values"][2]
        telefono_act = self.tree.item(tree_select)["values"][3]
        direccion_act = self.tree.item(tree_select)["values"][4]
        correo_act = self.tree.item(tree_select)["values"][5]

        top = tk.Toplevel(self)
        top.title("Modificar Proveedor")
        top.geometry("380x380+400+100")
        top.config(bg="#A6D2FE")
        top.resizable(False, False)
        top.transient(self.winfo_toplevel())
        top.grab_set()

        tk.Label(top, text="Empresa:", font=("Sans", 11, "bold"), bg="#A6D2FE").grid(row=0, column=0, padx=10, pady=8, sticky="e")
        e_empresa = tk.Entry(top, font=("Sans", 11))
        e_empresa.insert(0, empresa_act)
        e_empresa.grid(row=0, column=1, padx=10, pady=8)

        tk.Label(top, text="Contacto:", font=("Sans", 11, "bold"), bg="#A6D2FE").grid(row=1, column=0, padx=10, pady=8, sticky="e")
        e_contacto = tk.Entry(top, font=("Sans", 11))
        e_contacto.insert(0, contacto_act)
        e_contacto.grid(row=1, column=1, padx=10, pady=8)

        tk.Label(top, text="Teléfono:", font=("Sans", 11, "bold"), bg="#A6D2FE").grid(row=2, column=0, padx=10, pady=8, sticky="e")
        e_telefono = tk.Entry(top, font=("Sans", 11))
        e_telefono.insert(0, telefono_act)
        e_telefono.grid(row=2, column=1, padx=10, pady=8)

        tk.Label(top, text="Dirección:", font=("Sans", 11, "bold"), bg="#A6D2FE").grid(row=3, column=0, padx=10, pady=8, sticky="e")
        e_direccion = tk.Entry(top, font=("Sans", 11))
        e_direccion.insert(0, direccion_act)
        e_direccion.grid(row=3, column=1, padx=10, pady=8)

        tk.Label(top, text="Correo:", font=("Sans", 11, "bold"), bg="#A6D2FE").grid(row=4, column=0, padx=10, pady=8, sticky="e")
        e_correo = tk.Entry(top, font=("Sans", 11))
        e_correo.insert(0, correo_act)
        e_correo.grid(row=4, column=1, padx=10, pady=8)

        def guardar_cambios():
            try:
                con = sqlite3.connect(self.db_name)
                cursor = con.cursor()
                cursor.execute("""
                    UPDATE proveedores
                    SET empresa=?, contacto=?, telefono=?, direccion=?, correo=?
                    WHERE id=?
                """, (e_empresa.get(), e_contacto.get(), e_telefono.get(), e_direccion.get(), e_correo.get(), id_prov))
                con.commit()
                con.close()

                messagebox.showinfo("Éxito", "Proveedor actualizado correctamente.")
                self.limpiar_view()
                self.cargar_registros()
                top.destroy()
            except sqlite3.Error as err:
                messagebox.showerror("Error", f"No se pudo actualizar: {err}")

        btn_guardar = tk.Button(top, text="Guardar Cambios", font=("Sans", 11, "bold"), bg="#10B981", fg="white", command=guardar_cambios)
        btn_guardar.grid(row=5, column=0, columnspan=2, pady=20)

    def eliminar(self):
        if not self.tree.selection():
            messagebox.showerror("Error", "Seleccione un proveedor para eliminar.")
            return

        respuesta = messagebox.askyesno("Confirmar", "¿Está seguro de eliminar este proveedor?")
        if respuesta:
            tree_select = self.tree.selection()[0]
            id_prov = self.tree.item(tree_select)["values"][0]

            try:
                con = sqlite3.connect(self.db_name)
                cursor = con.cursor()
                cursor.execute("DELETE FROM proveedores WHERE id=?", (id_prov,))
                con.commit()
                con.close()

                messagebox.showinfo("Éxito", "Proveedor eliminado con éxito.")
                self.limpiar_view()
                self.cargar_registros()
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"No se pudo eliminar el proveedor: {e}")