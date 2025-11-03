import threading
import sys
import time

def main():
    filosofos = []
    threads = []
    n = 0

    while True:
        n = int(input("Ingrese el número de filósofos (mínimo 2): "))
        if n >= 2 and n <= 10:
            break
    
    semafaro = threading.Semaphore(n-1)

    filosofos = [Filosofo(i, nombre=f'Filosofo {i + 1}', cantidad=10, semafaro=semafaro) for i in range(n)]
    for i in range(n):
        filosofos[i].palillo_derecho = filosofos[(i + 1) % n].palillo_izquierdo
        threads.append(threading.Thread(target=filosofos[i].comerGUI))

    for thread in threads:
        thread.start()

    sys.stdout.flush()
    while any(filosofo.cantidad > 0 for filosofo in filosofos):
        print("\033[F" * len(filosofos), end="")
        for filosofo in filosofos:
            print(f'{filosofo.nombre}({filosofo.estado}) Platillos: {'#' * filosofo.cantidad})'.ljust(100) )
        sys.stdout.flush()
    
    for thread in threads:
        thread.join()


class Filosofo:
    def __init__(self, id, nombre="Filosofo", cantidad=0, semafaro=None):
        self.nombre = nombre
        self.id = id
        self.cantidad = cantidad
        self.palillo_izquierdo = Palillo()
        self.palillo_derecho = Palillo()
        self.semafaro = semafaro
        self.estado = 'Pensando'

    def comerGUI(self):
        while self.cantidad > 0:
            with self.semafaro:
                if self.palillo_izquierdo.disponible.acquire(blocking=False):
                    if self.palillo_derecho.disponible.acquire(blocking=False):
                        self.estado = 'Comiendo'
                        time.sleep(.5)  # Simula el tiempo de comer
                        self.cantidad -= 1
                        self.palillo_derecho.disponible.release()
                        self.palillo_izquierdo.disponible.release()
                    else:
                        self.estado = 'No pudo tomar palillo derecho'
                        self.palillo_izquierdo.disponible.release()
                else:
                    self.estado = 'No pudo tomar palillo izquierdo'
                        
        self.estado = 'Terminado'



    def comer(self):
        while self.cantidad > 0:
            with self.semafaro:
                if self.palillo_izquierdo.disponible.acquire(blocking=False):
                    if self.palillo_derecho.disponible.acquire(blocking=False):
                        print(f'{self.nombre} está comiendo.')
                        time.sleep(.5)  # Simula el tiempo de comer
                        self.cantidad -= 1
                        self.palillo_derecho.disponible.release()
                        self.palillo_izquierdo.disponible.release()
                    else:
                        print(f'{self.nombre} no pudo tomar el palillo derecho')
                        self.palillo_izquierdo.disponible.release()
                else:
                    print(f'{self.nombre} no pudo tomar el palillo izquierdo')
                        
        print(f'{self.nombre} ha terminado de comer.')

class Palillo:
    def __init__(self):
        self.disponible = threading.Lock()

main()