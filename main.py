import time
from sensors import setup, measure_distance, measure_weight, cleanup
from keypad import Keypad
from quiz import run_quiz
import database
from ui import display_message, display_ranking

def main():
    setup(); database.init_db()
    ROWS=[5,10,11,13]; COLS=[19,20,21,25]
    KEYS=[['1','2','3','A'],['4','5','6','B'],
          ['7','8','9','C'],['*','0','#','D']]
    kp=Keypad(ROWS,COLS,KEYS)

    display_message("Máquina lista")
    try:
      while True:
        display_message("Esperando envase…")
        if measure_distance()<15:
          display_message("¡Botella detectada!")
          code=""; display_message("Ingresa 4 dígitos:")
          while len(code)<4:
            k=None
            while k is None: k=kp.get_key()
            print(k, end="", flush=True); code+=k; time.sleep(0.3)
          print(); display_message(f"Código: {code}")

          pq=run_quiz(3); display_message(f"Puntos quiz: {pq}")
          w=measure_weight(); display_message(f"Peso: {w:.1f}g")
          pb=w/100; display_message(f"Puntos base: {pb:.1f}")
          total=pb+pq; display_message(f"Total: {total:.1f}")
          database.insert_record(code, total)
          display_ranking(database.get_ranking())
          display_message("Fin")
          time.sleep(5)
        time.sleep(1)
    except KeyboardInterrupt:
      print("\nApagando…")
    finally:
      cleanup()

if __name__=="__main__":
    main()
