Task 5 – Case-Insensitive Substring Match (with Pretty GUI)
------------------------------------------------------------
This folder contains the ROS 2 nodes and launch file for Task 5.

🎯 Goal:
Extend the book lookup system to support case-insensitive substring matching.
Demonstrate it with a new modern GUI interface.

📁 Files:
• book_server_extended.py  → extended service server
• book_pretty_gui.py       → Tkinter GUI client
• task5_pretty_gui.launch.py → launch both server and GUI
• CMakeLists.txt, package.xml → build configuration

⚙️ Build:
  cd ~/ros2_ws
  colcon build --packages-select week2_exercise
  source install/setup.bash

▶️ Run:
  ros2 launch week2_exercise task5_pretty_gui.launch.py

💡 Usage:
Type any part of a title (e.g. “gatsby”, “rings”, “brave”) to see the best match
and its shelf location. Matching is case-insensitive and based on substrings.

📸 Screenshot:
See the “Book Finder — Task 5” GUI window showing results like:
  Query: gatsby → available =True, location = Aisle 3, Shelf B2
