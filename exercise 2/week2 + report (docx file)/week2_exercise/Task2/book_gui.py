#!/usr/bin/env python3
import threading
import rclpy
from rclpy.node import Node
from tkinter import Tk, Label, Entry, Button, StringVar
from week2_exercise.srv import BookLookup

class BookGUI(Node):
    def __init__(self):
        super().__init__('book_gui')

        # Create client and wait for server
        self.cli = self.create_client(BookLookup, 'book_lookup')
        self.get_logger().info('Waiting for /book_lookup ...')
        while not self.cli.wait_for_service(timeout_sec=0.5):
            pass
        self.get_logger().info('Connected to /book_lookup')

        # --- Tkinter UI ---
        self.root = Tk()
        self.root.title("Book Lookup (Task 2 GUI)")
        Label(self.root, text="Title:").grid(row=0, column=0, padx=8, pady=8, sticky="e")
        self.entry = Entry(self.root, width=40)
        self.entry.insert(0, "The Great Gatsby")
        self.entry.grid(row=0, column=1, padx=8, pady=8)

        self.status = StringVar(value="Result will appear here.")
        Label(self.root, textvariable=self.status, width=50, anchor="w")\
            .grid(row=2, column=0, columnspan=2, padx=8, pady=8)

        Button(self.root, text="Search", command=self.on_search)\
            .grid(row=1, column=0, columnspan=2, pady=8)

        # Spin ROS in background so GUI stays responsive
        threading.Thread(target=lambda: rclpy.spin(self), daemon=True).start()

    def on_search(self):
        title = self.entry.get().strip()
        if not title:
            self.status.set("Please enter a title.")
            return
        req = BookLookup.Request()
        req.title = title
        future = self.cli.call_async(req)

        def done_cb(_):
            if future.result():
                resp = future.result()
                self.status.set(f"available={resp.available}, location='{resp.location}'")
                self.get_logger().info(self.status.get())
            else:
                self.status.set(f"Error: {future.exception()}")

        future.add_done_callback(done_cb)

def main():
    rclpy.init()
    gui = BookGUI()
    try:
        gui.root.mainloop()
    finally:
        gui.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()
