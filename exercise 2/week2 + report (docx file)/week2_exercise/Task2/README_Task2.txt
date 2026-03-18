Task 2 – Implement Service Server Node (with GUI)

This folder contains all files used for Task 2 demonstration.

Files:
- book_server.py              → Service server providing /book_lookup
- book_gui.py                 → Tkinter GUI client that queries /book_lookup
- task2_server_gui.launch.py  → Launch file (runs server + GUI together)
- CMakeLists.txt, package.xml → Package build configuration

How to Run:
1. Build the package:
   cd ~/ros2_ws
   colcon build --packages-select week2_exercise
   source install/setup.bash

2. Run Task 2 GUI demo:
   ros2 launch week2_exercise task2_server_gui.launch.py

3. A GUI window appears.
   Enter a book title (e.g., "1984" or "Some Unknown Book") and click "Search".
   The server responds with availability and location.
