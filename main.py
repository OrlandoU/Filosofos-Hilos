import threading
import sys
import time
import os
import random

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def main():
    clear()
    filosofos = []
    threads = []
    n = 0
    m = 0
    while True:
        print("Modos a elegir")
        print("1 - CMD")
        print('2 - GUI')
        m = int(input("Ingrese el numero de modo: "))

        if(m == 1 or m == 2):
            clear()
            break


    while True:
        n = int(input("Ingrese el número de filósofos (mínimo 2): "))
        if n < 2:
            print("El numero de filosofos debe ser mayor que 2")
        elif n>= 10:
            print("El numero de filosofos debe ser menor de 10")
        else:
            clear()
            break

    #Semafaro en n -1
    semafaro = threading.Semaphore(n-1)

    filosofos = [Filosofo(i, nombre=f'Filosofo {i + 1}', cantidad= random.randint(1, 10), semafaro=semafaro) for i in range(n)]
    #Generando los hilos por cada filosofo
    for i in range(n):
        filosofos[i].palillo_derecho = filosofos[(i + 1) % n].palillo_izquierdo
        threads.append(threading.Thread(target= filosofos[i].comerGUI if m == 2 else filosofos[i].comer))

    #Comenzando cada hilo
    for thread in threads:
        thread.start()

    #Imprimiendo en caso de ser modo 2
    if(m == 2):
        while any(filosofo.cantidad > 0 for filosofo in filosofos):
            print("\033[F" * (len(filosofos)), end="")
            for filosofo in filosofos:
                print(f'{filosofo.nombre}({filosofo.estado}) Platillos: {'#' * filosofo.cantidad})'.ljust(100) )
            sys.stdout.flush()
        
        print("\033[F" * (len(filosofos)), end="")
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

    #Comer con representacion Grafica
    def comerGUI(self):
        while self.cantidad > 0:
            self.estado = 'Pensando'
            with self.semafaro:
                if self.palillo_izquierdo.lock.acquire(blocking=False):
                    if self.palillo_derecho.lock.acquire(blocking=False):
                        self.estado = 'Comiendo'
                        time.sleep(.5)
                        self.cantidad -= 1
                        self.palillo_derecho.lock.release()
                        self.palillo_izquierdo.lock.release()
                    else:
                        self.estado = 'No pudo tomar palillo derecho'
                        self.palillo_izquierdo.lock.release()
                else:
                    self.estado = 'No pudo tomar palillo izquierdo'
            
        self.estado = 'Termino'


    #Comer normal
    def comer(self):
        while self.cantidad > 0:
            print(f'{self.nombre} esta pensando')
            with self.semafaro:
                if self.palillo_izquierdo.lock.acquire(blocking=False):
                    self.palillo_izquierdo.disponible = False
                    if self.palillo_derecho.lock.acquire(blocking=False):
                        self.palillo_derecho.disponible = False
                        print(f'{self.nombre} está comiendo.')
                        self.cantidad -= 1
                        time.sleep(.3)
                        
                        self.palillo_derecho.disponible = True
                        self.palillo_derecho.lock.release()
                        self.palillo_izquierdo.lock.release()
                    else:
                        self.palillo_izquierdo.disponible = True
                        print(f'{self.nombre} no pudo tomar el palillo derecho')
                        self.palillo_izquierdo.lock.release()
                else:
                    self.palillo_izquierdo.disponible = True
                    print(f'{self.nombre} no pudo tomar el palillo izquierdo')

        print(f'{self.nombre} ha terminado de comer.')


class Palillo:
    def __init__(self):
        self.lock = threading.Lock()
        self.disponible = True

main()