import tkinter as tk
from tkinter import simpledialog, messagebox, ttk
import threading
import time

from sensors import setup, measure_distance, measure_weight, cleanup
from quiz import run_quiz
import database

DIST_THRESHOLD = 15  # cm  

class RecyclingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Máquina Expendedora de Reciclaje")
        self.geometry("800x480")
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        # Estado
        self.status = tk.Label(self, text="Inicializando...", font=("Arial",24))
        self.status.pack(pady=20)

        # Ranking
        cols = ("Usuario","Puntos")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=6)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, anchor=tk.CENTER, width=150)
        self.tree.pack(pady=20)

        # Botón de salida
        tk.Button(self, text="Salir", command=self.on_close).pack(side=tk.BOTTOM, pady=10)

        # Preparar hardware y DB
        setup()
        database.init_db()

        # Arrancar loop en hilo para no bloquear la GUI
        threading.Thread(target=self.sensor_loop, daemon=True).start()

    def sensor_loop(self):
        while True:
            dist = measure_distance()
            if dist < DIST_THRESHOLD:
                self.status.config(text="📦 Botella detectada!")
                time.sleep(1)
                self.handle_interaction()
                time.sleep(5)
            else:
                self.status.config(text="⌛ Esperando envase…")
            time.sleep(1)

    def handle_interaction(self):
        # 1) Código de usuario
        code = simpledialog.askstring("Identificación", "Ingresa tu código (4 dígitos):", parent=self)
        if not code or len(code)!=4:
            messagebox.showwarning("Error", "Código inválido", parent=self)
            return

        # 2) Quiz de sumas
        puntos_quiz = run_quiz(3)
        messagebox.showinfo("Quiz terminado", f"Puntos extra: {puntos_quiz}", parent=self)

        # 3) Medir peso
        peso = measure_weight()
        puntos_base = peso / 100
        messagebox.showinfo("Peso medido", f"Peso: {peso:.1f} g\nPuntos base: {puntos_base:.1f}", parent=self)

        # 4) Guardar y actualizar ranking
        total = puntos_base + puntos_quiz
        database.insert_record(code, total)
        self.update_ranking()

    def update_ranking(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for user, pts in database.get_ranking():
            self.tree.insert("", tk.END, values=(user, f"{pts:.1f}"))

    def on_close(self):
        cleanup()
        self.destroy()

if __name__ == "__main__":
    app = RecyclingApp()
    app.mainloop()
