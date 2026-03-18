import tkinter as tk
import random
import time
import threading

def run_gui():
    window = tk.Tk()
    window.title("Temperature Monitor")
    label = tk.Label(window, text="Waiting for data...", font=("Arial", 18))
    label.pack(padx=20, pady=20)

    def update_temp():
        while True:
            temp = round(random.uniform(15, 45), 2)
            color = "red" if temp > 30 else "green"
            label.config(text=f"{temp} °C", fg=color)
            time.sleep(1)

    threading.Thread(target=update_temp, daemon=True).start()
    window.mainloop()

if __name__ == "__main__":
    run_gui()
