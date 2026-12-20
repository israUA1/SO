import sys
from dataclasses import dataclass
from pathlib import Path

from memoria import simular

MEMORIA_TOTAL = 2000


@dataclass
class Proceso:
    nombre: str
    llegada: int
    memoria: int
    duracion: int


def interpretar_proceso(campos, numero_linea):
    if len(campos) != 4:
        raise ValueError(f"Línea {numero_linea}: se esperan cuatro campos.")

    nombre, texto_llegada, texto_memoria, texto_duracion = campos
    try:
        llegada = int(texto_llegada)
        memoria = int(texto_memoria)
        duracion = int(texto_duracion)
    except ValueError:
        raise ValueError(f"Línea {numero_linea}: llegada, memoria y duración deben ser enteros.")

    if llegada < 0:
        raise ValueError(f"Línea {numero_linea}: la llegada debe ser cero o mayor.")
    if not 1 <= memoria <= MEMORIA_TOTAL:
        raise ValueError(f"Línea {numero_linea}: la memoria debe estar entre 1 y {MEMORIA_TOTAL}.")
    if duracion <= 0:
        raise ValueError(f"Línea {numero_linea}: la duración debe ser positiva.")

    # El nombre se usará entre corchetes. La palabra hueco indica memoria libre.
    if nombre.lower() == "hueco" or "[" in nombre or "]" in nombre:
        raise ValueError(f"Línea {numero_linea}: nombre reservado o incompatible con la salida.")

    return Proceso(nombre, llegada, memoria, duracion)


def leer_procesos(ruta):
    procesos = []
    with open(ruta, encoding="utf-8-sig") as archivo:
        for numero_linea, linea in enumerate(archivo, start=1):
            campos = linea.split()
            if campos:
                procesos.append(interpretar_proceso(campos, numero_linea))

    if not procesos:
        raise ValueError("El archivo no contiene procesos.")

    procesos.sort(key=lambda proceso: proceso.llegada)
    return procesos


def elegir_algoritmo():
    print("1. Mejor hueco")
    print("2. Peor hueco")
    while True:
        opcion = input("Elige 1 o 2: ").strip()
        if opcion == "1":
            return "mejor"
        if opcion == "2":
            return "peor"


def ejecutar(ruta_entrada):
    salida = Path("particiones.txt")
    if Path(ruta_entrada).resolve() == salida.resolve():
        raise ValueError("El archivo de entrada y el de salida coinciden.")

    procesos = leer_procesos(ruta_entrada)
    algoritmo = elegir_algoritmo()
    with salida.open("w", encoding="utf-8") as archivo:
        simular(procesos, algoritmo, MEMORIA_TOTAL, archivo)
    print("Resultado guardado en particiones.txt")


def main():
    if len(sys.argv) != 2:
        print("Uso: python3 gestormemoria.py archivo.txt")
        return 1
    try:
        ejecutar(sys.argv[1])
    except (OSError, ValueError, EOFError) as error:
        print(f"Error: {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
