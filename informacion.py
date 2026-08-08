import os
import sqlite3
import sys
import tkinter as tk
from tkinter import *
from tkinter import ttk, messagebox

if getattr(sys, 'frozen', False):
    DIR_BASE = os.path.dirname(sys.executable)
else:
    DIR_BASE = os.path.dirname(os.path.abspath(__file__))


class Informacion(tk.Frame):

    db_name = os.path.join(DIR_BASE, "database.db")

    def __init__(self, padre):
        super().__init__(padre)
        self.config(bg="#F3F4F6")
        self.widgets()

    def widgets(self):
        header_frame = tk.Frame(self, bg="#1F2937", height=60)
        header_frame.pack(fill=tk.X, side=tk.TOP)
        title = tk.Label(header_frame, text="INFORMACIÓN Y ESTADÍSTICAS DEL SISTEMA", font=("Sans", 16, "bold"), fg="white", bg="#1F2937")
        title.pack(pady=15)

        body_container = tk.Frame(self, bg="#F3F4F6")
        body_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Tarjetas de Resumen KPI
        kpi_frame = tk.Frame(body_container, bg="#F3F4F6")
        kpi_frame.pack(fill=tk.X, pady=(0, 20))

        self.card_ventas = self.crear_card(kpi_frame, "Total Ventas", "0", "#3B82F6")
        self.card_articulos = self.crear_card(kpi_frame, "Artículos Registrados", "0", "#10B981")
        self.card_clientes = self.crear_card(kpi_frame, "Clientes Registrados", "0", "#F59E0B")
        self.card_proveedores = self.crear_card(kpi_frame, "Proveedores", "0", "#8B5CF6")

        self.card_ventas.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=5)
        self.card_articulos.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=5)
        self.card_clientes.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=5)
        self.card_proveedores.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=5)

        # Información General
        info_frame = tk.LabelFrame(body_container, text=" Ficha Técnica del Proyecto ", font=("Sans", 12, "bold"), bg="white", fg="#1F2937", padx=20, pady=20)
        info_frame.pack(fill=tk.BOTH, expand=True)

        info_text = (
            "Sistema de Punto de Venta (POS) - MiniMarket\n"
            "--------------------------------------------------\n"
            "• Desarrollado con: Python 3.x & Tkinter GUI\n"
            "• Gestor de Base de Datos: SQLite3\n"
            "• Arquitectura: Modular POO (Frames integrados en Contenedor Principal)\n\n"
            "Créditos y Datos de la Materia:\n"
            "• Estudiante / Programador: Pedro José Gómez Almonte\n"
            "• Matrícula: 1-235-9651\n"
            "• Proyecto Base: Inspirado en InnovaSoft Code POS Tutorial\n"
        )

        lbl_info = tk.Label(info_frame, text=info_text, font=("Sans", 11), justify="left", bg="white", fg="#374151")
        lbl_info.pack(anchor="w", pady=10)

        btn_actualizar = tk.Button(info_frame, text="🔄 Actualizar Métricas del Sistema", font=("Sans", 11, "bold"), bg="#1F2937", fg="white", cursor="hand2", command=self.actualizar_metricas)
        btn_actualizar.pack(anchor="w", pady=10)

        self.actualizar_metricas()

    def crear_card(self, parent, titulo, valor_inicial, color_accent):
        card = tk.Frame(parent, bg="white", highlightbackground=color_accent, highlightthickness=2, padx=15, pady=15)
        
        lbl_title = tk.Label(card, text=titulo, font=("Sans", 10, "bold"), fg="#6B7280", bg="white")
        lbl_title.pack(anchor="w")

        lbl_val = tk.Label(card, text=valor_inicial, font=("Sans", 20, "bold"), fg="#111827", bg="white")
        lbl_val.pack(anchor="w", pady=(5, 0))

        card.lbl_val = lbl_val
        return card

    def actualizar_metricas(self):
        total_ventas = self.obtener_conteo("ventas")
        total_articulos = self.obtener_conteo("articulos")
        total_clientes = self.obtener_conteo("clientes")
        total_proveedores = self.obtener_conteo("proveedores")

        self.card_ventas.lbl_val.config(text=str(total_ventas))
        self.card_articulos.lbl_val.config(text=str(total_articulos))
        self.card_clientes.lbl_val.config(text=str(total_clientes))
        self.card_proveedores.lbl_val.config(text=str(total_proveedores))

    def obtener_conteo(self, tabla):
        try:
            con = sqlite3.connect(self.db_name)
            cursor = con.cursor()
            cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
            count = cursor.fetchone()[0]
            con.close()
            return count
        except sqlite3.Error:
            return 0