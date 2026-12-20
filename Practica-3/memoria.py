from dataclasses import dataclass

UNIDAD = 100


@dataclass
class Particion:
    inicio: int
    tamano: int
    nombre: str = "hueco"
    fin: int | None = None


def iniciar_memoria(total):
    return [Particion(0, total)]


def buscar_hueco(particiones, cantidad, algoritmo):
    elegido = None

    for indice, particion in enumerate(particiones):
        if particion.nombre != "hueco" or particion.tamano < cantidad:
            continue

        if elegido is None:
            elegido = indice
            continue

        tamano_elegido = particiones[elegido].tamano
        if algoritmo == "mejor" and particion.tamano < tamano_elegido:
            elegido = indice
        elif algoritmo == "peor" and particion.tamano > tamano_elegido:
            elegido = indice

    return elegido


def asignar_memoria(particiones, proceso, algoritmo, instante):
    # Redondeamos hacia arriba a un múltiplo de 100.
    bloques = (proceso.memoria + UNIDAD - 1) // UNIDAD
    cantidad = bloques * UNIDAD
    indice = buscar_hueco(particiones, cantidad, algoritmo)
    if indice is None:
        return False

    hueco = particiones[indice]
    fin = instante + proceso.duracion
    particiones[indice] = Particion(hueco.inicio, cantidad, proceso.nombre, fin)

    sobrante = hueco.tamano - cantidad
    if sobrante > 0:
        inicio_sobrante = hueco.inicio + cantidad
        particiones.insert(indice + 1, Particion(inicio_sobrante, sobrante))

    return True


def liberar_memoria(particiones, indice):
    parte = particiones[indice]
    parte.nombre = "hueco"
    parte.fin = None

    if indice + 1 < len(particiones):
        derecha = particiones[indice + 1]
        if derecha.nombre == "hueco":
            parte.tamano += derecha.tamano
            particiones.pop(indice + 1)

    if indice > 0:
        izquierda = particiones[indice - 1]
        if izquierda.nombre == "hueco":
            izquierda.tamano += parte.tamano
            particiones.pop(indice)


def guardar_estado(archivo, instante, particiones):
    tramos = []
    for parte in particiones:
        tramos.append(f"[{parte.inicio} {parte.nombre} {parte.tamano}]")
    print(instante, *tramos, file=archivo)


def simular(procesos, algoritmo, total, archivo):
    particiones = iniciar_memoria(total)
    pendientes = []
    siguiente = 0
    instante = procesos[0].llegada

    while True:
        # Recorremos de derecha a izquierda porque al liberar se pueden unir huecos.
        for indice in range(len(particiones) - 1, -1, -1):
            if particiones[indice].fin == instante:
                liberar_memoria(particiones, indice)
                guardar_estado(archivo, instante, particiones)

        while siguiente < len(procesos) and procesos[siguiente].llegada == instante:
            pendientes.append(procesos[siguiente])
            siguiente += 1

        siguen_esperando = []
        for proceso in pendientes:
            if asignar_memoria(particiones, proceso, algoritmo, instante):
                guardar_estado(archivo, instante, particiones)
            else:
                siguen_esperando.append(proceso)
        pendientes = siguen_esperando

        eventos = [parte.fin for parte in particiones if parte.fin is not None]
        if siguiente < len(procesos):
            eventos.append(procesos[siguiente].llegada)
        if not eventos:
            return

        instante = min(eventos)
