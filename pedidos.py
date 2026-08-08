
import os
import sys
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
if getattr(sys, 'frozen', False):
    DIR_BASE = os.path.dirname(sys.executable)
else:
    DIR_BASE = os.path.dirname(os.path.abspath(__file__))

db_name = os.path.join(DIR_BASE, "database.db")

class Pedidos(tk.Frame):

    db_name = os.path.join(DIR_BASE, "database.db")

    def __init__(self, padre):
        super().__init__(padre)
        self.config(bg="#F5F5F5")
        self.crear_tabla_pedidos()
        self.widgets()
        self.cargar_proveedores_cb()
        self.cargar_registros()

    def crear_tabla_pedidos(self):
        try:
            con = sqlite3.connect(self.db_name)
            cursor = con.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS pedidos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    proveedor TEXT NOT NULL,
                    producto TEXT NOT NULL,
                    cantidad INTEGER NOT NULL,
                    fecha TEXT NOT NULL,
                    estado TEXT NOT NULL
                )
            """)
            con.commit()
            con.close()
        except sqlite3.Error as e:
            messagebox.showerror("Error de Base de Datos", f"Error al inicializar la tabla de pedidos: {e}")

    def widgets(self):
        title_frame = tk.Frame(self, bg="#1F2937", height=50)
        title_frame.pack(fill=tk.X, side=tk.TOP)
        title_label = tk.Label(title_frame, text="MÓDULO DE PEDIDOS Y REPOSTURAS", font=("Sans", 16, "bold"), fg="white", bg="#1F2937")
        title_label.pack(pady=10)

        main_container = tk.Frame(self, bg="#F5F5F5")
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        form_frame = tk.LabelFrame(main_container, text=" Registrar Pedido de Compra ", font=("Sans", 12, "bold"), bg="#A6D2FE", fg="#1F2937", padx=15, pady=15)
        form_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        tk.Label(form_frame, text="Proveedor:", font=("Sans", 10, "bold"), bg="#A6D2FE").grid(row=0, column=0, sticky="w", pady=5)
        self.cb_proveedor = ttk.Combobox(form_frame, font=("Sans", 11), state="readonly", width=23)
        self.cb_proveedor.grid(row=1, column=0, pady=(0, 10), sticky="w")

        tk.Label(form_frame, text="Producto / Descripción:", font=("Sans", 10, "bold"), bg="#A6D2FE").grid(row=2, column=0, sticky="w", pady=5)
        self.entry_producto = tk.Entry(form_frame, font=("Sans", 11), width=25)
        self.entry_producto.grid(row=3, column=0, pady=(0, 10), sticky="w")

        tk.Label(form_frame, text="Cantidad Unidades:", font=("Sans", 10, "bold"), bg="#A6D2FE").grid(row=4, column=0, sticky="w", pady=5)
        self.entry_cantidad = tk.Entry(form_frame, font=("Sans", 11), width=25)
        self.entry_cantidad.grid(row=5, column=0, pady=(0, 10), sticky="w")

        tk.Label(form_frame, text="Estado del Pedido:", font=("Sans", 10, "bold"), bg="#A6D2FE").grid(row=6, column=0, sticky="w", pady=5)
        self.cb_estado = ttk.Combobox(form_frame, values=["Pendiente", "Recibido", "Cancelado"], font=("Sans", 11), state="readonly", width=23)
        self.cb_estado.set("Pendiente")
        self.cb_estado.grid(row=7, column=0, pady=(0, 15), sticky="w")

        btn_frame = tk.Frame(form_frame, bg="#A6D2FE")
        btn_frame.grid(row=8, column=0, sticky="we", pady=10)
        
        btn_registrar = tk.Button(btn_frame, text="Crear Pedido", font=("Sans", 10, "bold"), bg="#10B981", fg="white", cursor="hand2", command=self.registrar)
        btn_registrar.pack(fill=tk.X, pady=3)

        btn_cambiar_estado = tk.Button(btn_frame, text="Cambiar Estado", font=("Sans", 10, "bold"), bg="#F59E0B", fg="white", cursor="hand2", command=self.cambiar_estado)
        btn_cambiar_estado.pack(fill=tk.X, pady=3)

        btn_eliminar = tk.Button(btn_frame, text="Eliminar Pedido", font=("Sans", 10, "bold"), bg="#EF4444", fg="white", cursor="hand2", command=self.eliminar)
        btn_eliminar.pack(fill=tk.X, pady=3)

        btn_limpiar = tk.Button(btn_frame, text="Limpiar Formulario", font=("Sans", 10), bg="#6B7280", fg="white", cursor="hand2", command=self.limpiar_campos)
        btn_limpiar.pack(fill=tk.X, pady=3)

        table_frame = tk.Frame(main_container, bg="#F5F5F5")
        table_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        columns = ("id", "proveedor", "producto", "cantidad", "fecha", "estado")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        self.tree.heading("id", text="ID")
        self.tree.heading("proveedor", text="Proveedor")
        self.tree.heading("producto", text="Producto")
        self.tree.heading("cantidad", text="Cant.")
        self.tree.heading("fecha", text="Fecha Reg.")
        self.tree.heading("estado", text="Estado")

        self.tree.column("id", width=40, anchor="center")
        self.tree.column("proveedor", width=140)
        self.tree.column("producto", width=140)
        self.tree.column("cantidad", width=60, anchor="center")
        self.tree.column("fecha", width=110, anchor="center")
        self.tree.column("estado", width=100, anchor="center")

        scrollbar_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar_y.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)

    def cargar_proveedores_cb(self):
        try:
            con = sqlite3.connect(self.db_name)
            cursor = con.cursor()
            cursor.execute("SELECT empresa FROM proveedores")
            provs = [r[0] for r in cursor.fetchall()]
            con.close()
            self.cb_proveedor["values"] = provs
        except sqlite3.Error:
            self.cb_proveedor["values"] = []

    def registrar(self):
        prov = self.cb_proveedor.get()
        prod = self.entry_producto.get().strip()
        cant = self.entry_cantidad.get().strip()
        estado = self.cb_estado.get()

        if not prov or not prod or not cant:
            messagebox.showerror("Error", "Por favor complete todos los campos obligatorios.")
            return

        if not cant.isdigit():
            messagebox.showerror("Error", "La cantidad debe ser un entero válido.")
            return

        fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M")

        try:
            con = sqlite3.connect(self.db_name)
            cursor = con.cursor()
            cursor.execute("""
                INSERT INTO pedidos (proveedor, producto, cantidad, fecha, estado)
                VALUES (?, ?, ?, ?, ?)
            """, (prov, prod, int(cant), fecha_actual, estado))
            con.commit()
            con.close()

            messagebox.showinfo("Éxito", "Pedido creado satisfactoriamente.")
            self.limpiar_view()
            self.cargar_registros()
            self.limpiar_campos()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se pudo guardar el pedido: {e}")

    def cargar_registros(self):
        try:
            con = sqlite3.connect(self.db_name)
            cursor = con.cursor()
            cursor.execute("SELECT * FROM pedidos")
            rows = cursor.fetchall()

            for row in rows:
                self.tree.insert("", "end", values=row)
            con.close()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"No se cargaron los pedidos: {e}")

    def limpiar_view(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def limpiar_campos(self):
        self.cb_proveedor.set("")
        self.entry_producto.delete(0, tk.END)
        self.entry_cantidad.delete(0, tk.END)
        self.cb_estado.set("Pendiente")
        self.cargar_proveedores_cb()

    def cambiar_estado(self):
        if not self.tree.selection():
            messagebox.showerror("Error", "Seleccione un pedido para actualizar su estado.")
            return

        tree_select = self.tree.selection()[0]
        id_pedido = self.tree.item(tree_select)["values"][0]
        estado_actual = self.tree.item(tree_select)["values"][5]

        top = tk.Toplevel(self)
        top.title("Actualizar Estado de Pedido")
        top.geometry("300x180+450+150")
        top.config(bg="#A6D2FE")
        top.resizable(False, False)
        top.transient(self.winfo_toplevel())
        top.grab_set()

        tk.Label(top, text="Nuevo Estado:", font=("Sans", 11, "bold"), bg="#A6D2FE").pack(pady=(20, 10))
        cb_nuevo_est = ttk.Combobox(top, values=["Pendiente", "Recibido", "Cancelado"], font=("Sans", 11), state="readonly")
        cb_nuevo_est.set(estado_actual)
        cb_nuevo_est.pack(pady=5)

        def actualizar():
            try:
                con = sqlite3.connect(self.db_name)
                cursor = con.cursor()
                cursor.execute("UPDATE pedidos SET estado=? WHERE id=?", (cb_nuevo_est.get(), id_pedido))
                con.commit()
                con.close()

                messagebox.showinfo("Éxito", "Estado actualizado correctamente.")
                self.limpiar_view()
                self.cargar_registros()
                top.destroy()
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"Error actualizando estado: {e}")

        btn = tk.Button(top, text="Actualizar", font=("Sans", 10, "bold"), bg="#10B981", fg="white", command=actualizar)
        btn.pack(pady=15)

    def eliminar(self):
        if not self.tree.selection():
            messagebox.showerror("Error", "Seleccione un pedido para eliminar.")
            return

        if messagebox.askyesno("Confirmar", "¿Desea eliminar el registro del pedido?"):
            tree_select = self.tree.selection()[0]
            id_pedido = self.tree.item(tree_select)["values"][0]

            try:
                con = sqlite3.connect(self.db_name)
                cursor = con.cursor()
                cursor.execute("DELETE FROM pedidos WHERE id=?", (id_pedido,))
                con.commit()
                con.close()

                messagebox.showinfo("Éxito", "Pedido eliminado.")
                self.limpiar_view()
                self.cargar_registros()
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"Error al eliminar pedido: {e}")