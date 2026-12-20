from dataclasses import dataclass

UNIDAD = 100


@dataclass
class Particion:
    inicio: int
    tamano: int
    nombre: str = "hueco"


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


def asignar_memoria(particiones, proceso, algoritmo):
    # Redondeamos hacia arriba a un múltiplo de 100.
    bloques = (proceso.memoria + UNIDAD - 1) // UNIDAD
    cantidad = bloques * UNIDAD
    indice = buscar_hueco(particiones, cantidad, algoritmo)
    if indice is None:
        return False

    hueco = particiones[indice]
    particiones[indice] = Particion(hueco.inicio, cantidad, proceso.nombre)

    sobrante = hueco.tamano - cantidad
    if sobrante > 0:
        inicio_sobrante = hueco.inicio + cantidad
        particiones.insert(indice + 1, Particion(inicio_sobrante, sobrante))

    return True
