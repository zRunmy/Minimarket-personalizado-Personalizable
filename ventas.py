"""NOTA ESPECIAL: Se agrego una opción para limpiar las facturas"""

# Los comentarios SÍ son importantes. No pensé usar tantos.
# Organizar un poco las importaciones(todavía no tenía el cargador, asi que lo hago en una pc con linux)
import reportlab 
import sqlite3
import os
import sys
import tkinter as tk
#From's
from datetime import datetime
from tkinter import ttk, messagebox
#Para generar PDF
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

if getattr(sys, 'frozen', False):
    DIR_BASE = os.path.dirname(sys.executable)
else:
    DIR_BASE = os.path.dirname(os.path.abspath(__file__))

DB_NAME = os.path.join(DIR_BASE, "database.db")

class Ventas(tk.Frame):
    db_name = DB_NAME
    
    def __init__(self, padre):
        super().__init__(padre)
        self.con = sqlite3.connect(self.db_name)
        self.cur = self.con.cursor()
        self.precio_actual = 0.0  
        self.stock_actual = 0     
        self.costo_actual = 0.0    
        self.factura_actual = self.obtener_siguiente_factura()  
        self.widgets()
        self.cargar_comboboxes() # Llenar clientes y productos

    def widgets(self):
        labelFrame = tk.LabelFrame(self, text="Ventas", font="sans 12 bold", bg="#C6D9E3")
        labelFrame.place(x=25, y=30, width=1045, height=180)

        # Cliente
        tk.Label(labelFrame, text="Cliente:", font="sans 14 bold", bg="#C6D9E3").place(x=10, y=11)
        self.entry_cliente = ttk.Combobox(labelFrame, font="sans 14 bold")
        self.entry_cliente.place(x=120, y=8, width=260, height=40)
        self.entry_cliente.bind("<KeyRelease>", self.filtrar_clientes)
        # Cambio: Botón de recarga llama al nuevo método
        tk.Button(labelFrame, text="🔄", font="sans 12", command=self.actualizar_comboboxes_y_stock).place(x=385, y=8, width=35, height=40)

        # Producto
        tk.Label(labelFrame, text="Producto:", font="sans 14 bold", bg="#C6D9E3").place(x=10, y=70)
        self.entry_producto = ttk.Combobox(labelFrame, font="sans 14 bold")
        self.entry_producto.place(x=120, y=60, width=260, height=40)
        self.entry_producto.bind("<<ComboboxSelected>>", self.obtener_stock_y_precio)
        self.entry_producto.bind("<KeyRelease>", self.filtrar_productos)
        self.entry_producto.bind("<FocusOut>", self.obtener_stock_y_precio)
        # Cambio: Botón de recarga llama al nuevo método
        tk.Button(labelFrame, text="🔄", font="sans 12", command=self.actualizar_comboboxes_y_stock).place(x=385, y=60, width=35, height=40)

        # Cantidad
        tk.Label(labelFrame, text="Cantidad:", font="sans 14 bold", bg="#C6D9E3").place(x=500, y=11)
        self.entry_cantidad = ttk.Entry(labelFrame, font="sans 14 bold")
        self.entry_cantidad.place(x=610, y=8, width=100, height=40)

        # Stock y Factura
        self.label_stock = tk.Label(labelFrame, text="Stock: -", font="sans 14 bold", bg="#C6D9E3")
        self.label_stock.place(x=500, y=70)
        self.label_factura = tk.Label(labelFrame, text=f"Factura #: {self.factura_actual}", font="sans 14 bold", bg="#C6D9E3")
        self.label_factura.place(x=750, y=11)

        tk.Button(labelFrame, text="Agregar Artículo", font="sans 14 bold", command=self.agregar_articulo).place(x=90, y=120, width=200, height=40)
        tk.Button(labelFrame, text="Eliminar Artículo", font="sans 14 bold", command=self.eliminar_articulo).place(x=310, y=120, width=200, height=40)
        tk.Button(labelFrame, text="Editar Artículo", font="sans 14 bold", command=self.editar_articulo).place(x=530, y=120, width=200, height=40)
        tk.Button(labelFrame, text="Limpiar Lista", font="sans 14 bold", command=self.limpiar_lista).place(x=750, y=120, width=200, height=40)

        treeframe = tk.Frame(self, bg="white")
        treeframe.place(x=25, y=220, width=1045, height=300)

        scrol_y = ttk.Scrollbar(treeframe, orient="vertical")
        self.tre = ttk.Treeview(treeframe, columns=("Factura", "Cliente", "Producto", "Precio", "Cantidad", "Total", "Costo"),
                                displaycolumns=("Factura", "Cliente", "Producto", "Precio", "Cantidad", "Total"),
                                show="headings", yscrollcommand=scrol_y.set)
        scrol_y.config(command=self.tre.yview)
        scrol_y.pack(side="right", fill="y")
        self.tre.pack(expand=True, fill="both")

        columnas = [("Factura", 80), ("Cliente", 200), ("Producto", 250), ("Precio", 100), ("Cantidad", 100), ("Total", 120)]
        for col, ancho in columnas:
            self.tre.heading(col, text=col)
            self.tre.column(col, width=ancho, anchor="center")

        # Controles Inferiores
        self.label_precio_total = tk.Label(self, text="Precio a Pagar: $ 0.00", font="sans 18 bold", bg="#C6D9E3")
        self.label_precio_total.place(x=680, y=540)
        tk.Button(self, text="Pagar", font="sans 14 bold", command=self.abrir_ventana_pago).place(x=25, y=540, width=180, height=40)
        tk.Button(self, text="Ver Ventas Realizadas", font="sans 14 bold", command=self.ver_ventas_realizadas).place(x=215, y=540, width=220, height=40)

    def actualizar_comboboxes_y_stock(self):
        """Recarga la lista de productos y consulta inmediatamente el stock actualizado."""
        self.cargar_comboboxes()
        self.obtener_stock_y_precio(None)

    def procesar_pago(self, monto_pagado, total_a_pagar):
        fecha_actual = datetime.now().strftime("%Y-%m-%d")
        hora_actual = datetime.now().strftime("%H:%M:%S")

        articulos_factura = []
        num_factura = self.factura_actual
        nombre_cliente = self.entry_cliente.get().strip()

        try:
            for item in self.tre.get_children():
                factura, cliente, producto, precio, cantidad, total, costo = self.tre.item(item)['values']

                self.cur.execute(
                    "INSERT INTO ventas (factura, cliente, articulo, precio, cantidad, total, fecha, hora, costo) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (factura, cliente, producto, precio, cantidad, total, fecha_actual, hora_actual, costo)
                )

                self.cur.execute(
                    "UPDATE articulos SET stock = stock - ? WHERE articulo = ?",
                    (cantidad, producto)
                )

                articulos_factura.append({
                    "producto": producto,
                    "precio": float(precio),
                    "cantidad": int(cantidad),
                    "total": float(total)
                })

            self.con.commit()
        except sqlite3.Error as e:
            self.con.rollback()
            messagebox.showerror("Error de base de datos", f"No se pudo guardar la venta:\n{e}")
            return

        vuelto = monto_pagado - total_a_pagar

        datos_factura = {
            "num_factura": num_factura,
            "cliente": nombre_cliente,
            "fecha": fecha_actual,
            "hora": hora_actual,
            "articulos": articulos_factura,
            "total_a_pagar": total_a_pagar,
            "monto_pagado": monto_pagado,
            "vuelto": vuelto
        }

        self.generar_factura_pdf(datos_factura)

        messagebox.showinfo("Éxito", f"Venta procesada correctamente\nCambio: $ {vuelto:.2f}\nFactura PDF generada.")
        
        # Limpiar formulario
        self.limpiar_lista()
        self.entry_cantidad.delete(0, tk.END)
        self.entry_producto.set("")
        
        # Actualizar la lista y reajustar el stock visible a "Stock: -"
        self.actualizar_comboboxes_y_stock()

        # Avanzar el número de factura para la siguiente venta
        self.factura_actual += 1
        self.label_factura.config(text=f"Factura #: {self.factura_actual}")
    def cargar_comboboxes(self):
        try:
            self.cur.execute("SELECT nombre FROM clientes")
            self.lista_clientes = [row[0] for row in self.cur.fetchall()]
            self.entry_cliente['values'] = self.lista_clientes
            
            self.cur.execute("SELECT articulo FROM articulos WHERE LOWER(estado)='activo'")
            self.lista_productos = [row[0] for row in self.cur.fetchall()]
            self.entry_producto['values'] = self.lista_productos
        except sqlite3.Error as e:
            print("Error al cargar comboboxes:", e)

    def filtrar_clientes(self, event):
        texto = self.entry_cliente.get()
        if texto == "":
            self.entry_cliente["values"] = self.lista_clientes
        else:
            self.entry_cliente["values"] = [c for c in self.lista_clientes if texto.lower() in c.lower()]

    def filtrar_productos(self, event):
        texto = self.entry_producto.get()
        if texto == "":
            self.entry_producto["values"] = self.lista_productos
        else:
            self.entry_producto["values"] = [p for p in self.lista_productos if texto.lower() in p.lower()]

    def obtener_siguiente_factura(self):
        try:
            self.cur.execute("SELECT MAX(factura) FROM ventas")
            res = self.cur.fetchone()
            if res and res[0] is not None:
                return res[0] + 1
            return 1
        except sqlite3.Error as e:
            print("Error al obtener número de factura:", e)
            return 1

    def obtener_stock_y_precio(self, event):
        prod = self.entry_producto.get()
        self.cur.execute("SELECT stock, precio, costo FROM articulos WHERE articulo=?", (prod,))
        res = self.cur.fetchone()
        if res:
            self.stock_actual, self.precio_actual, self.costo_actual = res
            self.label_stock.config(text=f"Stock: {self.stock_actual}")
        else:
            self.stock_actual = 0
            self.precio_actual = 0.0
            self.costo_actual = 0.0
            self.label_stock.config(text="Stock: -")

    def agregar_articulo(self):
        if not self.entry_cliente.get() or not self.entry_producto.get() or not self.entry_cantidad.get():
            messagebox.showwarning("Atención", "Complete cliente, producto y cantidad")
            return

        try:
            cant = int(self.entry_cantidad.get())
        except ValueError:
            messagebox.showerror("Error", "La cantidad debe ser un número entero")
            return

        if cant <= 0:
            messagebox.showerror("Error", "La cantidad debe ser mayor a 0")
            return

        if cant > self.stock_actual:
            messagebox.showerror("Error", f"Stock insuficiente. Disponible: {self.stock_actual}")
            return

        total = cant * self.precio_actual
        costo_linea = cant * self.costo_actual
        self.tre.insert("", "end", values=(self.factura_actual, self.entry_cliente.get(), self.entry_producto.get(), self.precio_actual, cant, total, costo_linea))
        self.actualizar_total_global()

    def eliminar_articulo(self):
        selected = self.tre.selection()
        if selected:
            self.tre.delete(selected)
            self.actualizar_total_global()

    def editar_articulo(self):
        messagebox.showinfo("Info", "Funcionalidad de edición seleccionada")

    def limpiar_lista(self):
        for item in self.tre.get_children():
            self.tre.delete(item)
        self.actualizar_total_global()

    def actualizar_total_global(self):
        total_acumulado = 0.0
        for item in self.tre.get_children():
            total_acumulado += float(self.tre.item(item)['values'][5])
        self.label_precio_total.config(text=f"Precio a Pagar: $ {total_acumulado:.2f}")

    def abrir_ventana_pago(self):
        if not self.tre.get_children():
            messagebox.showerror("Error", "No hay artículos en la lista")
            return

        total_a_pagar = sum(float(self.tre.item(item)['values'][5]) for item in self.tre.get_children())

        top = tk.Toplevel(self)
        top.title("Realizar pago")
        top.geometry("380x300+400+200")
        top.config(bg="#C6D9E3")
        top.resizable(False, False)
        top.transient(self.master)
        top.grab_set()
        top.focus_set()

        tk.Label(top, text="Realizar Pago", font="sans 18 bold", bg="#C6D9E3").pack(pady=15)
        tk.Label(top, text=f"Total a pagar: {total_a_pagar:.2f}", font="sans 13 bold", bg="#C6D9E3").pack(pady=5)
        tk.Label(top, text="Ingrese el monto pagado:", font="sans 12", bg="#C6D9E3").pack(pady=(15, 5))
        entry_monto = ttk.Entry(top, font="sans 13", justify="center")
        entry_monto.pack(pady=5)
        entry_monto.focus()

        def confirmar():
            try:
                monto_pagado = float(entry_monto.get().strip())
            except ValueError:
                messagebox.showerror("Error", "Ingrese un monto válido")
                return

            if monto_pagado < total_a_pagar:
                messagebox.showerror("Error", f"El monto pagado es insuficiente. Faltan $ {total_a_pagar - monto_pagado:.2f}")
                return

            top.destroy()
            self.procesar_pago(monto_pagado, total_a_pagar)

        tk.Button(top, text="Confirmar pago", font="sans 13 bold", command=confirmar).pack(pady=20)

    def generar_factura_pdf(self, datos):
        # Crear la carpeta 'facturas' si no existe
        carpeta_facturas = os.path.join(os.path.dirname(__file__), "facturas")
        if not os.path.exists(carpeta_facturas):
            os.makedirs(carpeta_facturas)

        nombre_archivo = os.path.join(carpeta_facturas, f"Factura_{datos['num_factura']}.pdf")
        doc = SimpleDocTemplate(nombre_archivo, pagesize=letter, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)

        styles = getSampleStyleSheet()
        estilo_titulo = ParagraphStyle("Titulo", parent=styles["Heading1"], alignment=1, fontSize=18, spaceAfter=10)
        estilo_normal = ParagraphStyle("NormalCustom", parent=styles["Normal"], fontSize=11, spaceAfter=4)
        estilo_encabezado_tabla = ParagraphStyle("HeaderTabla", parent=styles["Normal"], fontSize=10, fontName="Helvetica-Bold", alignment=1)

        elementos = []

        # Encabezado del documento
        elementos.append(Paragraph("<b>COMPROBANTE DE VENTA</b>", estilo_titulo))
        elementos.append(Spacer(1, 10))

        # Información general
        elementos.append(Paragraph(f"<b>Número de Factura:</b> {datos['num_factura']}", estilo_normal))
        elementos.append(Paragraph(f"<b>Cliente:</b> {datos['cliente']}", estilo_normal))
        elementos.append(Paragraph(f"<b>Fecha:</b> {datos['fecha']} {datos['hora']}", estilo_normal))
        elementos.append(Spacer(1, 15))

        # Tabla de artículos
        tabla_datos = [[
            Paragraph("Producto", estilo_encabezado_tabla),
            Paragraph("Precio Unitario", estilo_encabezado_tabla),
            Paragraph("Cantidad", estilo_encabezado_tabla),
            Paragraph("Total", estilo_encabezado_tabla)
        ]]

        for art in datos["articulos"]:
            tabla_datos.append([
                Paragraph(art["producto"], estilo_normal),
                f"$ {art['precio']:.2f}",
                str(art["cantidad"]),
                f"$ {art['total']:.2f}"
            ])

        t = Table(tabla_datos, colWidths=[220, 100, 80, 100])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#C6D9E3")),
            ('ALIGN', (1, 1), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
        ]))
        elementos.append(t)
        elementos.append(Spacer(1, 15))

        # Resumen del pago
        elementos.append(Paragraph(f"<b>Total a Pagar:</b> $ {datos['total_a_pagar']:.2f}", estilo_normal))
        elementos.append(Paragraph(f"<b>Monto Recibido:</b> $ {datos['monto_pagado']:.2f}", estilo_normal))
        elementos.append(Paragraph(f"<b>Cambio / Vuelto:</b> $ {datos['vuelto']:.2f}", estilo_normal))

        # Guardar PDF
        doc.build(elementos)

    def actualizar_numero_factura(self): #PARA ACTUALIZAR EL NUMERO DE FACTURA DESPUES DE ELIMINAR UNA FACTURA O VACIAR TODO
        """Recalcula el siguiente número de factura disponible y actualiza la etiqueta en la interfaz."""
        self.factura_actual = self.obtener_siguiente_factura()
        self.label_factura.config(text=f"Factura #: {self.factura_actual}")

    def ver_ventas_realizadas(self):
        top = tk.Toplevel(self)
        top.title("Ventas Realizadas")
        top.geometry("900x560+200+100")
        top.config(bg="#C6D9E3")

        top.transient(self.master)
        top.grab_set()
        top.focus_set()

        tk.Label(top, text="Ventas Realizadas", font="sans 20 bold", bg="#C6D9E3").pack(pady=10)

        frame_filtros = tk.Frame(top, bg="#C6D9E3")
        frame_filtros.pack(pady=5)

        tk.Label(frame_filtros, text="Número de Factura:", font="sans 12 bold", bg="#C6D9E3").grid(row=0, column=0, padx=5)
        entry_factura = ttk.Entry(frame_filtros, font="sans 12", width=12)
        entry_factura.grid(row=0, column=1, padx=5)

        tk.Label(frame_filtros, text="Nombre del Cliente:", font="sans 12 bold", bg="#C6D9E3").grid(row=0, column=2, padx=5)
        entry_cliente_filtro = ttk.Entry(frame_filtros, font="sans 12", width=20)
        entry_cliente_filtro.grid(row=0, column=3, padx=5)

        treeframe = tk.Frame(top, bg="white")
        treeframe.pack(padx=15, pady=10, fill="both", expand=True)

        scrol_y = ttk.Scrollbar(treeframe, orient="vertical")
        tre_ventas = ttk.Treeview(
            treeframe,
            columns=("Factura", "Cliente", "Producto", "Precio", "Cantidad", "Total", "Fecha", "Hora"),
            show="headings", yscrollcommand=scrol_y.set
        )
        scrol_y.config(command=tre_ventas.yview)
        scrol_y.pack(side="right", fill="y")
        tre_ventas.pack(expand=True, fill="both")

        columnas = [("Factura", 70), ("Cliente", 150), ("Producto", 200), ("Precio", 90),
                    ("Cantidad", 80), ("Total", 90), ("Fecha", 100), ("Hora", 90)]
        for col, ancho in columnas:
            tre_ventas.heading(col, text=col)
            tre_ventas.column(col, width=ancho, anchor="center")

        def cargar_ventas():
            for fila in tre_ventas.get_children():
                tre_ventas.delete(fila)

            query = "SELECT factura, cliente, articulo, precio, cantidad, total, fecha, hora FROM ventas WHERE 1=1"
            params = []

            factura_texto = entry_factura.get().strip()
            if factura_texto:
                try:
                    params.append(int(factura_texto))
                except ValueError:
                    messagebox.showwarning("Atención", "El número de factura debe ser un número entero")
                    return
                query += " AND factura=?"

            cliente_texto = entry_cliente_filtro.get().strip()
            if cliente_texto:
                query += " AND cliente LIKE ?"
                params.append(f"%{cliente_texto}%")

            query += " ORDER BY factura DESC"

            try:
                self.cur.execute(query, params)
                for fila in self.cur.fetchall():
                    tre_ventas.insert("", "end", values=fila)
            except sqlite3.Error as e:
                messagebox.showerror("Error de base de datos", f"No se pudieron cargar las ventas:\n{e}")

        # --- Funciones para Limpiar Facturas ---

        def eliminar_factura_seleccionada():
            selected = tre_ventas.selection()
            if not selected:
                messagebox.showwarning("Atención", "Seleccione una registro o factura de la lista para eliminar.")
                return

            valores = tre_ventas.item(selected[0])['values']
            num_factura = valores[0]

            respuesta = messagebox.askyesno(
                "Confirmar eliminación", 
                f"¿Está seguro de que desea eliminar todos los registros de la Factura #{num_factura}?"
            )
            
            if respuesta:
                try:
                    self.cur.execute("DELETE FROM ventas WHERE factura=?", (num_factura,))
                    self.con.commit()
                    messagebox.showinfo("Éxito", f"Factura #{num_factura} eliminada correctamente.")
                    
                    # Refrescar la tabla y recalcular el número de factura activo en el formulario principal
                    cargar_ventas()
                    self.actualizar_numero_factura()
                except sqlite3.Error as e:
                    self.con.rollback()
                    messagebox.showerror("Error de Base de Datos", f"No se pudo eliminar la factura:\n{e}")

        def vaciar_todas_las_ventas():
            respuesta = messagebox.askyesno(
                "¡Advertencia!", 
                "¿Desea ELIMINAR TODO el historial de ventas?\nEsta acción no se puede deshacer."
            )
            if respuesta:
                try:
                    self.cur.execute("DELETE FROM ventas")
                    self.con.commit()
                    messagebox.showinfo("Éxito", "Se han eliminado todas las ventas registradas.")
                    
                    # Al vaciar todo, la tabla queda limpia y Factura # vuelve a 1
                    cargar_ventas()
                    self.actualizar_numero_factura()
                except sqlite3.Error as e:
                    self.con.rollback()
                    messagebox.showerror("Error de Base de Datos", f"No se pudo vaciar el historial:\n{e}")

        # --- Panel de Botones Inferior ---
        frame_botones = tk.Frame(top, bg="#C6D9E3")
        frame_botones.pack(pady=(0, 15))

        tk.Button(frame_filtros, text="Filtrar", font="sans 12 bold", command=cargar_ventas).grid(row=0, column=4, padx=10)
        
        tk.Button(frame_botones, text="Eliminar Factura Seleccionada", font="sans 11 bold", bg="#E74C3C", fg="white", command=eliminar_factura_seleccionada).pack(side="left", padx=10)
        tk.Button(frame_botones, text="Vaciar Todo el Historial", font="sans 11 bold", bg="#95A5A6", fg="white", command=vaciar_todas_las_ventas).pack(side="left", padx=10)

        entry_factura.bind("<Return>", lambda e: cargar_ventas())
        entry_cliente_filtro.bind("<Return>", lambda e: cargar_ventas())

        cargar_ventas()