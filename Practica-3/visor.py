import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from gestormemoria import MEMORIA_TOTAL

COLORES = ("#1e40af", "#0f766e", "#6d28d9", "#a13a14", "#475569")


def leer_estados(ruta):
    estados = []
    for linea in Path(ruta).read_text(encoding="utf-8").splitlines():
        campos = linea.replace("[", " ").replace("]", " ").split()
        if not campos:
            continue
        if len(campos) < 4 or (len(campos) - 1) % 3 != 0:
            raise ValueError("Cada tramo necesita dirección, nombre y tamaño.")

        tiempo = int(campos[0])
        particiones = []
        siguiente_inicio = 0

        for i in range(1, len(campos), 3):
            inicio = int(campos[i])
            nombre = campos[i + 1]
            tamano = int(campos[i + 2])
            if inicio != siguiente_inicio or tamano <= 0:
                raise ValueError("Hay particiones fuera de orden o de tamaño inválido.")
            particiones.append((inicio, nombre, tamano))
            siguiente_inicio += tamano

        if siguiente_inicio != MEMORIA_TOTAL:
            raise ValueError("Las particiones de cada estado deben cubrir toda la memoria.")
        estados.append((tiempo, particiones))

    if not estados:
        raise ValueError("El archivo no contiene estados.")
    return estados


class Visor:
    def __init__(self, ventana):
        self.ventana = ventana
        self.estados = []
        self.indice = 0

        ventana.title("Gestor de memoria")
        ventana.geometry("760x420")
        ventana.minsize(540, 350)

        contenido = ttk.Frame(ventana, padding=16)
        contenido.pack(fill="both", expand=True)

        cabecera = ttk.Frame(contenido)
        cabecera.pack(fill="x")
        ttk.Label(cabecera, text="Gestor de memoria", font=("TkDefaultFont", 16, "bold")).pack(side="left")
        ttk.Button(cabecera, text="Abrir particiones.txt", command=self.abrir).pack(side="right")

        self.resumen = ttk.Label(contenido, text="Abre el archivo generado por la simulación.")
        self.resumen.pack(anchor="w", pady=(16, 6))

        self.barra = tk.Canvas(contenido, height=72, background="white", highlightthickness=0)
        self.barra.pack(fill="x")
        self.barra.bind("<Configure>", self.dibujar_barra)

        self.tabla = ttk.Treeview(contenido, columns=("inicio", "nombre", "tamano"), show="headings", height=5)
        for columna, titulo in (("inicio", "Dirección inicial"), ("nombre", "Proceso o hueco"), ("tamano", "Tamaño")):
            self.tabla.heading(columna, text=titulo)
            self.tabla.column(columna, width=120, anchor="center")
        self.tabla.pack(fill="both", expand=True, pady=10)

        controles = ttk.Frame(contenido)
        controles.pack(fill="x")
        self.anterior = ttk.Button(controles, text="Anterior", command=lambda: self.mover(-1), state="disabled")
        self.anterior.pack(side="left")
        self.siguiente = ttk.Button(controles, text="Siguiente", command=lambda: self.mover(1), state="disabled")
        self.siguiente.pack(side="right")

    def abrir(self):
        ruta = filedialog.askopenfilename(parent=self.ventana, filetypes=[("Archivos de texto", "*.txt")])
        if ruta:
            self.cargar(ruta)

    def cargar(self, ruta):
        try:
            self.estados = leer_estados(ruta)
        except (OSError, ValueError) as error:
            messagebox.showerror("No se pudo abrir el archivo", str(error), parent=self.ventana)
            return
        self.indice = 0
        self.mostrar_estado()

    def mover(self, salto):
        destino = self.indice + salto
        if 0 <= destino < len(self.estados):
            self.indice = destino
            self.mostrar_estado()

    def mostrar_estado(self):
        tiempo, particiones = self.estados[self.indice]
        self.resumen.configure(text=f"Instante {tiempo}  |  Cambio {self.indice + 1} de {len(self.estados)}")
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
        for particion in particiones:
            self.tabla.insert("", "end", values=particion)
        self.anterior.configure(state="normal" if self.indice > 0 else "disabled")
        self.siguiente.configure(state="normal" if self.indice + 1 < len(self.estados) else "disabled")
        self.dibujar_barra()

    def dibujar_barra(self, evento=None):
        self.barra.delete("all")
        if not self.estados:
            return

        ancho = self.barra.winfo_width()
        _, particiones = self.estados[self.indice]
        for indice, (inicio, nombre, tamano) in enumerate(particiones):
            izquierda = ancho * inicio / MEMORIA_TOTAL
            derecha = ancho * (inicio + tamano) / MEMORIA_TOTAL
            fondo = "#e2e8f0" if nombre == "hueco" else COLORES[indice % len(COLORES)]
            texto = "#1e293b" if nombre == "hueco" else "white"
            self.barra.create_rectangle(izquierda, 3, derecha, 55, fill=fondo, outline="white")
            if derecha - izquierda >= 14 * len(nombre):
                self.barra.create_text((izquierda + derecha) / 2, 29, text=nombre, fill=texto)
        self.barra.create_text(4, 65, text="0", anchor="w")
        self.barra.create_text(ancho - 4, 65, text=str(MEMORIA_TOTAL), anchor="e")


def main():
    ventana = tk.Tk()
    Visor(ventana)
    ventana.mainloop()


if __name__ == "__main__":
    main()
