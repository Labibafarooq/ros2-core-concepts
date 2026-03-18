Task 4 – Launch File  (with GUI Demonstration)

🎯 Assignment Requirement:
Write a Python launch file “book_lookup.launch.py” that:
 • Starts both the Book Lookup **server** and **client** nodes.
 • Sets the “book_title” parameter in the client to “The Great Gatsby”.
 • Uses a **TimerAction** to call the client after 5 seconds.

In this implementation, the same functionality is demonstrated
through a Tkinter GUI (graphical interface) for clearer visualization.

───────────────────────────────────────────────
Task 4 GUI – Auto Client Launch
───────────────────────────────────────────────
This launch file runs the Book Lookup server and a Tkinter GUI client together.
The GUI automatically queries “The Great Gatsby” after 5 seconds, demonstrating
the TimerAction feature in a visual interface.

───────────────────────────────────────────────
📁 Files Included
───────────────────────────────────────────────
• book_gui_auto.py      → GUI client node (Tkinter)
• book_server.py        → Service server node
• task4_gui.launch.py   → Launch file that starts both nodes
• CMakeLists.txt, package.xml → Build configuration

───────────────────────────────────────────────
⚙️ How to Build
───────────────────────────────────────────────
cd ~/ros2_ws
colcon build --packages-select week2_exercise
source install/setup.bash

───────────────────────────────────────────────
▶️ How to Run
───────────────────────────────────────────────
ros2 launch week2_exercise task4_gui.launch.py

───────────────────────────────────────────────
💡 What Happens
───────────────────────────────────────────────
1️⃣ Launch starts the server node immediately.
2️⃣ After 1.5 seconds, the GUI opens automatically.
3️⃣ After 5 seconds, the GUI sends an automatic request
   for “The Great Gatsby”.
4️⃣ The result (available=True, location='Aisle 3, Shelf B2')
   appears in the GUI label.

You can also type another title and click **Search**.

───────────────────────────────────────────────
📸 For Screenshot
───────────────────────────────────────────────
- Show the GUI window displaying the result.
- Terminal logs showing server activity:
  [book_server]: Request received for title: 'The Great Gatsby'
  [book_server]: Found: available=True, location='Aisle 3, Shelf B2'

───────────────────────────────────────────────
✅ Summary
───────────────────────────────────────────────
Task 4 demonstrates the use of a **launch file** in ROS 2 to:
 • Run multiple nodes simultaneously.
 • Pass parameters to a node.
 • Use a **TimerAction** to delay a client call.
This GUI version enhances visualization by showing the result
directly in a window instead of text output.

