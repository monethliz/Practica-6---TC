# vista.py
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
import xml.etree.ElementTree as ET
from xml.dom import minidom
import random
import os

class VistaAutomata:
    """Se encarga de darle formato de texto a las tuplas, tablas y JFLAP."""
    @staticmethod
    def formatear_quintupla(automata, nombre_automata):
        estados_str = "{" + ", ".join(sorted(list(automata.estados))) + "}"
        alfabeto_str = "{" + ", ".join(sorted(list(automata.alfabeto))) + "}"
        finales_str = "{" + ", ".join(sorted(list(automata.finales))) + "}"
        
        txt = f"--- Quíntupla del {nombre_automata} ---\n"
        txt += f"Q = {estados_str}\n"
        txt += f"Σ = {alfabeto_str}\n"
        txt += f"q0 = {automata.inicial}\n"
        txt += f"F = {finales_str}\n"
        return txt

    @staticmethod
    def formatear_tabla(automata):
        alfabeto = sorted(list(automata.alfabeto))
        lineas = []
        encabezado = f"{'Edo':<8} | " + " | ".join(f"{simb:<8}" for simb in alfabeto)
        lineas.append(encabezado)
        lineas.append("-" * len(encabezado))

        for estado in sorted(list(automata.estados)):
            fila = [f"{estado:<8}"]
            for simb in alfabeto:
                destinos = automata.obtener_destinos(estado, simb)
                if destinos and '-' not in destinos:
                    texto_destinos = ",".join(sorted(list(destinos)))
                else:
                    texto_destinos = "-"
                fila.append(f"{texto_destinos:<8}")
            lineas.append(" | ".join(fila))
            
        return "\n".join(lineas) + "\n"

    @staticmethod
    def generar_xml_jflap(automata):
        """Genera la estructura XML compatible con JFLAP (.jff)"""
        root = ET.Element("structure")
        ET.SubElement(root, "type").text = "fa"
        automaton_node = ET.SubElement(root, "automaton")

        id_map = {}
        for idx, estado in enumerate(sorted(list(automata.estados))):
            id_map[estado] = str(idx)
            state_node = ET.SubElement(automaton_node, "state", id=str(idx), name=estado)
            ET.SubElement(state_node, "x").text = str(random.randint(50, 400))
            ET.SubElement(state_node, "y").text = str(random.randint(50, 400))
            
            if estado == automata.inicial:
                ET.SubElement(state_node, "initial")
            if estado in automata.finales:
                ET.SubElement(state_node, "final")

        for origen, simbolos in automata.transiciones.items():
            for simbolo, destinos in simbolos.items():
                for dest in destinos:
                    if dest == '-': continue
                    trans_node = ET.SubElement(automaton_node, "transition")
                    ET.SubElement(trans_node, "from").text = id_map[origen]
                    ET.SubElement(trans_node, "to").text = id_map[dest]
                    
                    # Para JFLAP, epsilon se deja vacío
                    simb_jflap = "" if simbolo in ['ε', 'λ', 'e', 'E'] else simbolo
                    ET.SubElement(trans_node, "read").text = simb_jflap

        # Formatear el XML para que sea legible en la vista previa
        xml_str = ET.tostring(root, encoding='utf-8')
        parsed = minidom.parseString(xml_str)
        return parsed.toprettyxml(indent="    ")


class InterfazConversor:
    def __init__(self, ventana, controlador):
        self.ventana = ventana
        self.controlador = controlador
        self.ventana.title("Práctica 5 - Conversor de AFN a AFD")
        self.ventana.geometry("900x700")
        self.ventana.configure(padx=15, pady=15)

        self.reporte_generado = ""
        self.xml_afn = ""
        self.xml_afd = ""
        
        self.crear_elementos()

    def crear_elementos(self):
        # --- MARCO SUPERIOR (Cargar archivo) ---
        marco_top = tk.Frame(self.ventana)
        marco_top.pack(fill=tk.X, pady=(0, 10))

        self.btn_cargar = tk.Button(
            marco_top, text="Cargar Archivo (.txt)", command=self.cargar_y_convertir,
            font=("Arial", 11, "bold"), bg="#4CAF50", fg="white", padx=10, pady=5
        )
        self.btn_cargar.pack(side=tk.LEFT)

        self.lbl_estado = tk.Label(marco_top, text="Esperando archivo...", font=("Arial", 10, "italic"), fg="gray")
        self.lbl_estado.pack(side=tk.LEFT, padx=15)

        # --- SISTEMA DE PESTAÑAS (Notebook) ---
        self.notebook = ttk.Notebook(self.ventana)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # PESTAÑA 1: REPORTE DE TEXTO
        self.tab_texto = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_texto, text="Conversión de Texto")
        
        marco_btn_txt = tk.Frame(self.tab_texto)
        marco_btn_txt.pack(fill=tk.X, pady=5, padx=5)
        self.btn_guardar_txt = tk.Button(
            marco_btn_txt, text="Guardar Reporte (.txt)", command=self.guardar_reporte,
            font=("Arial", 10, "bold"), bg="#2196F3", fg="white", state=tk.DISABLED
        )
        self.btn_guardar_txt.pack(side=tk.LEFT)

        self.area_texto = ScrolledText(self.tab_texto, font=("Courier New", 10), bg="#1e1e1e", fg="#d4d4d4")
        self.area_texto.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # PESTAÑA 2: VISTA PREVIA JFLAP
        self.tab_jflap = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_jflap, text="Vista Previa JFLAP")

        marco_btn_jflap = tk.Frame(self.tab_jflap)
        marco_btn_jflap.pack(fill=tk.X, pady=5, padx=5)
        self.btn_guardar_jflap = tk.Button(
            marco_btn_jflap, text="Exportar 2 Archivos JFLAP (.jff)", command=self.guardar_jflap,
            font=("Arial", 10, "bold"), bg="#FF9800", fg="white", state=tk.DISABLED
        )
        self.btn_guardar_jflap.pack(side=tk.LEFT)

        # Split para mostrar XML del AFN y del AFD
        marco_split = tk.Frame(self.tab_jflap)
        marco_split.pack(fill=tk.BOTH, expand=True)

        frame_afn = tk.LabelFrame(marco_split, text="Archivo XML: AFN Entrada")
        frame_afn.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.area_afn = ScrolledText(frame_afn, font=("Courier New", 9), bg="#f5f5f5")
        self.area_afn.pack(fill=tk.BOTH, expand=True)

        frame_afd = tk.LabelFrame(marco_split, text="Archivo XML: AFD Salida")
        frame_afd.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.area_afd = ScrolledText(frame_afd, font=("Courier New", 9), bg="#f5f5f5")
        self.area_afd.pack(fill=tk.BOTH, expand=True)

    def cargar_y_convertir(self):
        ruta_archivo = filedialog.askopenfilename(
            title="Seleccionar archivo AFN",
            filetypes=(("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*"))
        )

        if not ruta_archivo: return

        self.lbl_estado.config(text=f"Procesando...", fg="blue")
        self.ventana.update()

        try:
            self.controlador.cargar_archivo(ruta_archivo)
            self.reporte_generado = self.controlador.obtener_reporte_conversion()
            self.xml_afn, self.xml_afd = self.controlador.obtener_archivos_jflap()

            # Llenar Pestaña 1
            self.area_texto.delete(1.0, tk.END)
            self.area_texto.insert(tk.END, self.reporte_generado)
            self.btn_guardar_txt.config(state=tk.NORMAL)

            # Llenar Pestaña 2
            self.area_afn.delete(1.0, tk.END)
            self.area_afn.insert(tk.END, self.xml_afn)
            self.area_afd.delete(1.0, tk.END)
            self.area_afd.insert(tk.END, self.xml_afd)
            self.btn_guardar_jflap.config(state=tk.NORMAL)

            self.lbl_estado.config(text="¡Conversión exitosa! Revisa las pestañas.", fg="green")

        except Exception as e:
            messagebox.showerror("Error", f"Ocurrió un error:\n\n{e}")
            self.lbl_estado.config(text="Error en la conversión.", fg="red")

    def guardar_reporte(self):
        ruta = filedialog.asksaveasfilename(
            title="Guardar reporte de texto", defaultextension=".txt",
            initialfile="Reporte_AFD.txt", filetypes=[("Archivos de texto", "*.txt")]
        )
        if ruta:
            with open(ruta, 'w', encoding='utf-8') as f:
                f.write(self.reporte_generado)
            messagebox.showinfo("Éxito", f"Reporte guardado en:\n{ruta}")

    def guardar_jflap(self):
        carpeta = filedialog.askdirectory(title="Selecciona la carpeta para guardar los archivos .jff")
        if carpeta:
            ruta_afn = os.path.join(carpeta, "AFN_entrada.jff")
            ruta_afd = os.path.join(carpeta, "AFD_salida.jff")
            
            with open(ruta_afn, 'w', encoding='utf-8') as f:
                f.write(self.xml_afn)
            with open(ruta_afd, 'w', encoding='utf-8') as f:
                f.write(self.xml_afd)
                
            messagebox.showinfo("Archivos Exportados", f"Se generaron los archivos para JFLAP:\n\n1. {ruta_afn}\n2. {ruta_afd}")