
import sqlite3
import os
import sys
import threading
import tkinter as tk
from PIL import Image, ImageTk
from tkinter import ttk, messagebox, filedialog

class Inventario(tk.Frame):
    db_name = os.path.join(os.path.dirname(__file__), "database.db") 

    def __init__(self, padre):
        super().__init__(padre)
        self.timer_articulos = None
        self.image_folder = os.path.join(os.path.dirname(__file__), "fotos")

        if not os.path.exists(self.image_folder):
            os.makedirs(self.image_folder)

        self.con = sqlite3.connect(self.db_name)
        self.cur = self.con.cursor()

        self.crear_tabla_articulos()
        self.widgets()
        self.articulos_combobox()
        self.cargar_articulos()

    def crear_tabla_articulos(self):
        try:
            self.cur.execute("""
                CREATE TABLE IF NOT EXISTS articulos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    articulo TEXT NOT NULL,
                    precio REAL NOT NULL,
                    costo REAL NOT NULL,
                    stock INTEGER NOT NULL,
                    estado TEXT NOT NULL,
                    image_path TEXT
                )
            """)
            self.con.commit()
        except sqlite3.Error as e:
            print("Error al crear tabla articulos:", e)

    def widgets(self):
        canvas_articulos = tk.LabelFrame(self, text="Artículos", font="Helvetica 14", bg="#42A5F5", fg="#212121")
        canvas_articulos.place(x=300, y=10, width=700, height=500)
        
        self.canvas = tk.Canvas(canvas_articulos, bg="#FFFFFF")
        self.scrollbar = tk.Scrollbar(canvas_articulos, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg="#D6DBDF")
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0,0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        lblframe_buscar = tk.LabelFrame(self, text="Buscar", font="Helvetica 14", bg="#D6DBDF", fg="#212121")
        lblframe_buscar.place(x=10, y=10, width=280, height=80)
    
        self.combo_buscar = ttk.Combobox(lblframe_buscar, font="Helvetica 12")
        self.combo_buscar.place(x=10, y=10, width=250, height=30)
        self.combo_buscar.bind("<<ComboboxSelected>>", self.on_combobox_select)
        self.combo_buscar.bind("<KeyRelease>", self.filtrar_articulos)

        lblframe_seleccion = tk.LabelFrame(self, text="Selección", font="Helvetica 14", bg="#D6DBDF", fg="#212121")
        lblframe_seleccion.place(x=10, y=95, width=280, height=190)
        
        self.label1 = tk.Label(lblframe_seleccion, text="Artículo:", font="Helvetica 12", bg="#D6DBDF", fg="#212121", wraplength=260)
        self.label1.place(x=5, y=5)
        
        self.label2 = tk.Label(lblframe_seleccion, text="Precio:", font="Helvetica 12", bg="#D6DBDF", fg="#212121", wraplength=260)
        self.label2.place(x=5, y=35)
        
        self.label3 = tk.Label(lblframe_seleccion, text="Costo:", font="Helvetica 12", bg="#D6DBDF", fg="#212121", wraplength=260)
        self.label3.place(x=5, y=65)
        
        self.label4 = tk.Label(lblframe_seleccion, text="Stock:", font="Helvetica 12", bg="#D6DBDF", fg="#212121", wraplength=260)
        self.label4.place(x=5, y=95)
        
        self.label5 = tk.Label(lblframe_seleccion, text="Estado:", font="Helvetica 12", bg="#D6DBDF", fg="#212121", wraplength=260)
        self.label5.place(x=5, y=125)
        
        lblframe_botones = tk.LabelFrame(self, bg="#1976D2", text="Opciones", font="Helvetica 14", fg="white")
        lblframe_botones.place(x=10, y=290, width=280, height=220)
        
        btn1 = tk.Button(lblframe_botones, text="Agregar", font="Helvetica 12", command=self.agregar_articulo)
        btn1.place(x=40, y=20, width=180, height=40)
        
        btn2 = tk.Button(lblframe_botones, text="Editar", font="Helvetica 12", command=self.editar_articulo)
        btn2.place(x=40, y=80, width=180, height=40)

    def load_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Imágenes", "*.png;*.jpg;*.jpeg;*.gif")])
        if file_path:
            image = Image.open(file_path)
            image = image.resize((200, 200), Image.LANCZOS)
            image_name = os.path.basename(file_path)
            image_save_path = os.path.join(self.image_folder, image_name)
            image.save(image_save_path)

            self.image_tk = ImageTk.PhotoImage(image)
            self.product_image = self.image_tk
            self.image_path = image_save_path

            img_label = tk.Label(self.frameimg, image=self.image_tk)
            img_label.place(x=0, y=0, width=200, height=200)

    def articulos_combobox(self):
        try:
            self.cur.execute("SELECT articulo FROM articulos")
            self.articulos = [row[0] for row in self.cur.fetchall()]
            self.combo_buscar['values'] = self.articulos
        except sqlite3.Error as e:
            self.articulos = []
            print("Error al cargar combobox:", e)

    def agregar_articulo(self):
        top = tk.Toplevel(self)
        top.title("Agregar Artículo")
        top.geometry("700x400+200+50")
        top.config(bg="#42A5F5")
        top.resizable(False, False)

        top.transient(self.master)
        top.grab_set()
        top.focus_set()
        top.lift()

        tk.Label(top, text="Artículo:", font="Helvetica 14", bg="#D6DBDF").place(x=20, y=20, width=80, height=25)
        entry_articulo = ttk.Entry(top, font="Helvetica 14")
        entry_articulo.place(x=120, y=20, width=250, height=30)

        tk.Label(top, text="Precio:", font="Helvetica 14", bg="#D6DBDF").place(x=20, y=60, width=80, height=25)
        entry_precio = ttk.Entry(top, font="Helvetica 14")
        entry_precio.place(x=120, y=60, width=250, height=30)

        tk.Label(top, text="Costo:", font="Helvetica 14", bg="#D6DBDF").place(x=20, y=100, width=80, height=25)
        entry_costo = ttk.Entry(top, font="Helvetica 14")
        entry_costo.place(x=120, y=100, width=250, height=30)

        tk.Label(top, text="Stock:", font="Helvetica 14", bg="#D6DBDF").place(x=20, y=140, width=80, height=25)
        entry_stock = ttk.Entry(top, font="Helvetica 14")
        entry_stock.place(x=120, y=140, width=250, height=30)

        tk.Label(top, text="Estado:", font="Helvetica 14", bg="#D6DBDF").place(x=20, y=180, width=80, height=25)
        entry_estado = ttk.Combobox(top, font="Helvetica 14", state="readonly", values=["Activo", "Inactivo"])
        entry_estado.place(x=120, y=180, width=250, height=30)
        entry_estado.current(0)

        self.frameimg = tk.Frame(top, bg="white", highlightbackground="gray", highlightthickness=1)
        self.frameimg.place(x=440, y=30, width=200, height=200)

        btnimage = tk.Button(top, text="Cargar imagen", font="Helvetica 12", command=self.load_image)
        btnimage.place(x=470, y=250, width=150, height=40)

        def guardar():
            articulo = entry_articulo.get().strip()
            precio_val = entry_precio.get().strip()
            costo_val = entry_costo.get().strip()
            stock_val = entry_stock.get().strip()
            estado = entry_estado.get().strip()

            if not articulo or not precio_val or not costo_val or not stock_val or not estado:
                messagebox.showerror("Error", "Todos los campos deben ser completados")
                return

            try:
                precio = float(precio_val)
                costo = float(costo_val)
                stock = int(stock_val)
            except ValueError:
                messagebox.showerror("Error", "Precio, costo y stock deben ser válidos (números)")
                return

            image_path = getattr(self, "image_path", os.path.join(self.image_folder, "default.png"))

            try:
                self.cur.execute(
                    "INSERT INTO articulos(articulo, precio, costo, stock, estado, image_path) VALUES (?, ?, ?, ?, ?, ?)",
                    (articulo, precio, costo, stock, estado, image_path)
                )
                self.con.commit()
                messagebox.showinfo("Éxito", "Artículo agregado correctamente")
                
                if hasattr(self, "image_path"):
                    del self.image_path

                # Limpieza de campos para poder ingresar otro producto
                entry_articulo.delete(0, tk.END)
                entry_precio.delete(0, tk.END)
                entry_costo.delete(0, tk.END)
                entry_stock.delete(0, tk.END)
                entry_estado.current(0)

                for widget in self.frameimg.winfo_children():
                    widget.destroy()

                self.cargar_articulos()
                self.articulos_combobox()

                entry_articulo.focus_set()

            except sqlite3.Error as e:
                print("Error al guardar artículo:", e)
                messagebox.showerror("Error", "Error al agregar el artículo")

        tk.Button(top, text="Guardar", font="Helvetica 12", command=guardar).place(x=50, y=260, width=150, height=40)
        tk.Button(top, text="Cancelar", font="Helvetica 12", command=top.destroy).place(x=220, y=260, width=150, height=40)

    def editar_articulo(self):
        articulo_original = self.combo_buscar.get().strip()

        if not articulo_original:
            messagebox.showwarning("Atención", "Seleccione un artículo del buscador para editar")
            return

        self.cur.execute(
            "SELECT articulo, precio, costo, stock, estado, image_path FROM articulos WHERE articulo=?",
            (articulo_original,)
        )
        resultado = self.cur.fetchone()

        if resultado is None:
            messagebox.showerror("Error", "No se encontró el artículo seleccionado")
            return

        articulo_db, precio_db, costo_db, stock_db, estado_db, image_path_db = resultado

        top = tk.Toplevel(self)
        top.title("Editar Artículo")
        top.geometry("700x400+200+50")
        top.config(bg="#42A5F5")
        top.resizable(False, False)

        top.transient(self.master)
        top.grab_set()
        top.focus_set()
        top.lift()

        tk.Label(top, text="Artículo:", font="Helvetica 14", bg="#D6DBDF").place(x=20, y=20, width=80, height=25)
        entry_articulo = ttk.Entry(top, font="Helvetica 14")
        entry_articulo.insert(0, articulo_db)
        entry_articulo.place(x=120, y=20, width=250, height=30)

        tk.Label(top, text="Precio:", font="Helvetica 14", bg="#D6DBDF").place(x=20, y=60, width=80, height=25)
        entry_precio = ttk.Entry(top, font="Helvetica 14")
        entry_precio.insert(0, str(precio_db))
        entry_precio.place(x=120, y=60, width=250, height=30)

        tk.Label(top, text="Costo:", font="Helvetica 14", bg="#D6DBDF").place(x=20, y=100, width=80, height=25)
        entry_costo = ttk.Entry(top, font="Helvetica 14")
        entry_costo.insert(0, str(costo_db))
        entry_costo.place(x=120, y=100, width=250, height=30)

        tk.Label(top, text="Stock:", font="Helvetica 14", bg="#D6DBDF").place(x=20, y=140, width=80, height=25)
        entry_stock = ttk.Entry(top, font="Helvetica 14")
        entry_stock.insert(0, str(stock_db))
        entry_stock.place(x=120, y=140, width=250, height=30)

        tk.Label(top, text="Estado:", font="Helvetica 14", bg="#D6DBDF").place(x=20, y=180, width=80, height=25)
        entry_estado = ttk.Combobox(top, font="Helvetica 14", state="readonly", values=["Activo", "Inactivo"])
        entry_estado.place(x=120, y=180, width=250, height=30)
        if estado_db and estado_db.strip().lower() == "inactivo":
            entry_estado.current(1)
        else:
            entry_estado.current(0)

        self.frameimg = tk.Frame(top, bg="white", highlightbackground="gray", highlightthickness=1)
        self.frameimg.place(x=440, y=30, width=200, height=200)

        if image_path_db and os.path.exists(image_path_db):
            try:
                image = Image.open(image_path_db)
                image = image.resize((200, 200), Image.LANCZOS)
                self.image_tk = ImageTk.PhotoImage(image)
                tk.Label(self.frameimg, image=self.image_tk).place(x=0, y=0, width=200, height=200)
                self.image_path = image_path_db
            except Exception:
                pass

        btnimage = tk.Button(top, text="Cargar imagen", font="Helvetica 12", command=self.load_image)
        btnimage.place(x=470, y=250, width=150, height=40)

        def guardar_cambios():
            articulo = entry_articulo.get().strip()
            precio_val = entry_precio.get().strip()
            costo_val = entry_costo.get().strip()
            stock_val = entry_stock.get().strip()
            estado = entry_estado.get().strip()

            if not articulo or not precio_val or not costo_val or not stock_val or not estado:
                messagebox.showerror("Error", "Todos los campos deben ser completados")
                return

            try:
                precio = float(precio_val)
                costo = float(costo_val)
                stock = int(stock_val)
            except ValueError:
                messagebox.showerror("Error", "Precio, costo y stock deben ser válidos (números)")
                return

            image_path = getattr(self, "image_path", image_path_db)

            try:
                self.cur.execute(
                    "UPDATE articulos SET articulo=?, precio=?, costo=?, stock=?, estado=?, image_path=? WHERE articulo=?",
                    (articulo, precio, costo, stock, estado, image_path, articulo_original)
                )
                self.con.commit()
                messagebox.showinfo("Éxito", "Artículo actualizado correctamente")

                if hasattr(self, "image_path"):
                    del self.image_path

                top.destroy()
                self.cargar_articulos()
                self.articulos_combobox()
            except sqlite3.Error as e:
                print("Error al actualizar artículo:", e)
                messagebox.showerror("Error", "Error al editar el artículo")

        tk.Button(top, text="Guardar", font="Helvetica 12", command=guardar_cambios).place(x=50, y=260, width=150, height=40)
        tk.Button(top, text="Cancelar", font="Helvetica 12", command=top.destroy).place(x=220, y=260, width=150, height=40)

    def cargar_articulos(self, filtro=None, categoria=None):
        self.after(0, self._cargar_articulo, filtro, categoria)

    def _cargar_articulo(self, filtro=None, categoria=None):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        query = "SELECT articulo, precio, image_path FROM articulos"
        params = []

        if filtro:
            query += " WHERE articulo LIKE ?"
            params.append(f'%{filtro}%')

        try:
            self.cur.execute(query, params)
            articulos = self.cur.fetchall()
        except sqlite3.Error as e:
            articulos = []
            print("Error al cargar artículos:", e)

        self.row = 0
        self.column = 0

        for articulo, precio, image_path in articulos:
            self.mostrar_articulo(articulo, precio, image_path)

    def seleccionar_articulo_directo(self, nombre_articulo):
        self.combo_buscar.set(nombre_articulo)
        self.actualizar_label()

    def mostrar_articulo(self, articulo, precio, image_path):
        article_frame = tk.Frame(self.scrollable_frame, bg="white", relief="solid", bd=1, cursor="hand2")
        article_frame.grid(row=self.row, column=self.column, padx=10, pady=10)

        article_frame.bind("<Button-1>", lambda e, a=articulo: self.seleccionar_articulo_directo(a))

        if image_path and os.path.exists(image_path):
            try:
                image = Image.open(image_path)
                image = image.resize((150, 150), Image.LANCZOS)
                imagen = ImageTk.PhotoImage(image)
                image_label = tk.Label(article_frame, image=imagen, bg="white", cursor="hand2")
                image_label.image = imagen
                image_label.pack(expand=True, fill="both")
                
                image_label.bind("<Button-1>", lambda e, a=articulo: self.seleccionar_articulo_directo(a))
            except Exception:
                pass

        name_label = tk.Label(article_frame, text=articulo, bg="white", anchor="w", wraplength=150, font="Helvetica 10 bold", cursor="hand2")
        name_label.pack(side="top", fill="x")
        name_label.bind("<Button-1>", lambda e, a=articulo: self.seleccionar_articulo_directo(a))

        precio_label = tk.Label(article_frame, text=f"Precio: ${precio:.2f}", bg="white", anchor="w", wraplength=150, font="Helvetica 10", cursor="hand2")
        precio_label.pack(side="bottom", fill="x")
        precio_label.bind("<Button-1>", lambda e, a=articulo: self.seleccionar_articulo_directo(a))

        self.column += 1
        if self.column > 3:
            self.column = 0
            self.row += 1

    def on_combobox_select(self, event):
        self.actualizar_label()

    def filtrar_articulos(self, event=None):
        texto = self.combo_buscar.get().strip()
        self.cargar_articulos(filtro=texto if texto else None)

    def actualizar_label(self, event=None):
        articulo_seleccionado = self.combo_buscar.get()

        try:
            self.cur.execute("SELECT articulo, precio, costo, stock, estado FROM articulos WHERE articulo=?", (articulo_seleccionado,))
            resultado = self.cur.fetchone()

            if resultado is not None:
                articulo, precio, costo, stock, estado = resultado

                self.label1.config(text=f"Artículo: {articulo}")
                self.label2.config(text=f"Precio: ${precio}")
                self.label3.config(text=f"Costo: ${costo}")
                self.label4.config(text=f"Stock: {stock}")
                self.label5.config(text=f"Estado: {estado}")

                estado_comprobar = estado.lower()
                if estado_comprobar == "activo":
                    self.label5.config(fg="green")
                elif estado_comprobar == "inactivo":
                    self.label5.config(fg="red")
                else:
                    self.label5.config(fg="black")
            else:
                self.label1.config(text="Artículo: No encontrado")
        except sqlite3.Error as e:
            print(f"Error: {e}")