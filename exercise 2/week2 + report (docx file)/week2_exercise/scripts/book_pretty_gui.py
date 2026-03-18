#!/usr/bin/env python3
# Pretty Book Search GUI for Task 5
import threading
import rclpy
from rclpy.node import Node
from tkinter import Tk, StringVar
from tkinter import ttk
from week2_exercise.srv import BookLookup

class PrettyBookGUI(Node):
    def __init__(self):
        super().__init__('book_pretty_gui')

        # --- ROS client ---
        self.cli = self.create_client(BookLookup, 'book_lookup')
        self.get_logger().info('Waiting for /book_lookup ...')
        while not self.cli.wait_for_service(timeout_sec=0.5):
            pass
        self.get_logger().info('Connected to /book_lookup')

        # --- Tk window ---
        self.root = Tk()
        self.root.title("📚 Book Finder — Task 5 (Substring, Case-Insensitive)")
        self.root.geometry("760x520")
        self.root.minsize(700, 500)

        # --- Theming (ttk) ---
        style = ttk.Style()
        # Use a themed style (clam looks modern-ish)
        try:
            style.theme_use('clam')
        except Exception:
            pass

        PRIMARY_BG = "#0f172a"   # slate-900
        CARD_BG    = "#111827"   # gray-900
        ACCENT     = "#22d3ee"   # cyan-400
        TEXT       = "#e5e7eb"   # gray-200
        SUBTEXT    = "#9ca3af"   # gray-400
        OKGREEN    = "#34d399"   # emerald-400
        WARN       = "#f59e0b"   # amber-500

        self.root.configure(bg=PRIMARY_BG)
        style.configure("TLabel",      background=PRIMARY_BG, foreground=TEXT, font=("Segoe UI", 11))
        style.configure("Title.TLabel", background=PRIMARY_BG, foreground=TEXT, font=("Segoe UI Semibold", 18))
        style.configure("Hint.TLabel", background=PRIMARY_BG, foreground=SUBTEXT, font=("Segoe UI", 10))
        style.configure("Accent.TButton", font=("Segoe UI Semibold", 11))
        style.map("Accent.TButton",
                  foreground=[('active', TEXT)],
                  background=[('active', ACCENT)])

        style.configure("Card.TFrame", background=CARD_BG, relief="flat")
        style.configure("Card.TLabel", background=CARD_BG, foreground=TEXT, font=("Segoe UI", 12))
        style.configure("Badge.TLabel", background=CARD_BG, foreground=OKGREEN, font=("Segoe UI Semibold", 11))

        # --- Header ---
        header = ttk.Frame(self.root, style="Card.TFrame", padding=(18, 16))
        header.pack(fill="x", padx=16, pady=(16, 8))

        ttk.Label(header, text="Book Finder", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(header, text="Type any part of a title (case-insensitive). Uses the extended server for best match.",
                  style="Hint.TLabel").grid(row=1, column=0, sticky="w", pady=(4, 0))

        # --- Search bar ---
        search_row = ttk.Frame(self.root, style="Card.TFrame", padding=(16, 12))
        search_row.pack(fill="x", padx=16, pady=(0, 12))

        self.query_var = StringVar(value="gatsby")
        self.entry = ttk.Entry(search_row, textvariable=self.query_var, width=48, font=("Segoe UI", 12))
        self.entry.grid(row=0, column=0, sticky="w", padx=(0, 12))
        self.entry.bind("<Return>", lambda e: self.on_search())

        self.search_btn = ttk.Button(search_row, text="Search", style="Accent.TButton", command=self.on_search)
        self.search_btn.grid(row=0, column=1, sticky="w")

        # --- Content area: left result card + right history ---
        content = ttk.Frame(self.root, style="Card.TFrame", padding=(16,16))
        content.pack(fill="both", expand=True, padx=16, pady=(0,16))
        content.grid_columnconfigure(0, weight=3)
        content.grid_columnconfigure(1, weight=2)
        content.grid_rowconfigure(0, weight=1)

        # Result Card
        self.result_card = ttk.Frame(content, style="Card.TFrame", padding=(16,16))
        self.result_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        ttk.Label(self.result_card, text="Result", style="Title.TLabel").grid(row=0, column=0, sticky="w")

        self.badge_var = StringVar(value="waiting")
        self.badge = ttk.Label(self.result_card, textvariable=self.badge_var, style="Badge.TLabel")
        self.badge.grid(row=0, column=1, sticky="e")

        ttk.Label(self.result_card, text="Query", style="Hint.TLabel").grid(row=1, column=0, sticky="w", pady=(12,0))
        self.query_echo = ttk.Label(self.result_card, text="—", style="Card.TLabel")
        self.query_echo.grid(row=2, column=0, sticky="w")

        ttk.Label(self.result_card, text="Availability", style="Hint.TLabel").grid(row=3, column=0, sticky="w", pady=(12,0))
        self.avail_label = ttk.Label(self.result_card, text="—", style="Card.TLabel")
        self.avail_label.grid(row=4, column=0, sticky="w")

        ttk.Label(self.result_card, text="Location", style="Hint.TLabel").grid(row=5, column=0, sticky="w", pady=(12,0))
        self.location_label = ttk.Label(self.result_card, text="—", style="Card.TLabel")
        self.location_label.grid(row=6, column=0, sticky="w")

        # History panel
        history = ttk.Frame(content, style="Card.TFrame", padding=(16,16))
        history.grid(row=0, column=1, sticky="nsew")
        ttk.Label(history, text="History", style="Title.TLabel").pack(anchor="w")

        self.tree = ttk.Treeview(history, columns=("q","available","location"), show="headings", height=12)
        self.tree.heading("q", text="Query")
        self.tree.heading("available", text="Available")
        self.tree.heading("location", text="Location")
        self.tree.column("q", width=140)
        self.tree.column("available", width=80, anchor="center")
        self.tree.column("location", width=160)
        self.tree.pack(fill="both", expand=True, pady=(8,0))

        # Start ROS spinning in background so UI stays responsive
        threading.Thread(target=lambda: rclpy.spin(self), daemon=True).start()

    def on_search(self):
        q = self.query_var.get().strip()
        self.query_echo.config(text=q if q else "—")
        self.badge_var.set("searching…")
        self.avail_label.config(text="—")
        self.location_label.config(text="—")

        if not q:
            self.badge_var.set("enter a title")
            return

        req = BookLookup.Request()
        req.title = q
        future = self.cli.call_async(req)

        def done_cb(_):
            if future.result():
                resp = future.result()
                available = "True" if resp.available else "False"
                self.badge_var.set("done")
                self.avail_label.config(text=available)
                self.location_label.config(text=resp.location or "N/A")

                # add to history
                self.tree.insert("", "end", values=(q, available, resp.location))
                # log
                self.get_logger().info(f"UI → q='{q}', available={resp.available}, location='{resp.location}'")
            else:
                self.badge_var.set("error")
                err = str(future.exception())
                self.avail_label.config(text="Error")
                self.location_label.config(text=err)
                self.get_logger().error(f"Service call failed: {err}")

        future.add_done_callback(done_cb)

def main():
    rclpy.init()
    app = PrettyBookGUI()
    try:
        app.root.mainloop()
    finally:
        app.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()
