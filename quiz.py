import random

def run_quiz(n=3):
    puntos = 0
    for i in range(1,n+1):
        a,b = random.randint(1,10), random.randint(1,10)
        while True:
            try:
                r = int(input(f"Pregunta {i}: {a}+{b} = "))
                break
            except ValueError:
                print("¡Número, por favor!")
        if r==a+b:
            print("¡Correcto!\n"); puntos+=1
        else:
            print(f"Fallaste. Era {a+b}\n")
    return puntos
