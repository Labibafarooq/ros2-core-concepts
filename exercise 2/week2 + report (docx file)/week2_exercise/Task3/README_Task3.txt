Task 3 – Service Client Node

🎯 Objective:
To implement a ROS 2 node that acts as a **client** to the `/book_lookup` service
(created in Task 2). The client sends a book title (provided as a parameter)
to the service and prints the server’s response: whether the book is available
and its shelf location.

───────────────────────────────────────────────
📁 Files Included
───────────────────────────────────────────────
• book_client.py
    - Client node that sends requests to /book_lookup.
    - Reads the parameter "book_title" (default: "The Great Gatsby").
    - Prints the response: available=True/False and location="...".

• CMakeLists.txt
• package.xml
    - Contain build and runtime dependencies (rclpy, rosidl, etc.).

• params.yaml (optional)
    - Stores default parameters for the client.

───────────────────────────────────────────────
⚙️ How to Build
───────────────────────────────────────────────
cd ~/ros2_ws
colcon build --packages-select week2_exercise
source install/setup.bash

───────────────────────────────────────────────
▶️ How to Run
───────────────────────────────────────────────
1️⃣ Start the server (from Task 2):
    ros2 run week2_exercise book_server.py

2️⃣ In another terminal, run the client:
    ros2 run week2_exercise book_client.py

    # or override the parameter
    ros2 run week2_exercise book_client.py --ros-args -p book_title:='"1984"'

    # or use the params file
    ros2 run week2_exercise book_client.py --ros-args --params-file \
      ~/ros2_ws/src/week2_exercise/Task3/params.yaml

Expected output:
    [INFO] [book_client]: Sending request for title: 'The Great Gatsby'
    [INFO] [book_client]: Response: available=True, location='Aisle 3, Shelf B2'

───────────────────────────────────────────────
🧠 Conceptual Difference Between Task 2 & Task 3
───────────────────────────────────────────────
• **Task 2 (Server Node)**  
  - Node: `book_server.py`  
  - Role: Provides the `/book_lookup` service.  
  - Stores a dictionary of book titles and locations.  
  - Waits for requests and replies with availability and shelf info.  
  - Acts as the “library database” or **information provider**.

• **Task 3 (Client Node)**  
  - Node: `book_client.py`  
  - Role: Requests information from `/book_lookup`.  
  - Sends a parameterized book title to the server.  
  - Prints the response with availability and location.  
  - Acts as the “library assistant” or **requester**.

🗣️ Analogy:
Client → “Hey server, do you have *1984*?”
Server → “Yes! It’s at Aisle 2, Shelf C4.”

───────────────────────────────────────────────
📸 What to Screenshot
───────────────────────────────────────────────
• **Terminal 1 (Server)**:  
  Shows “Request received…” and “Found / Not found” logs.  
• **Terminal 2 (Client)**:  
  Shows “Sending request…” and “Response: available=…, location='…'”.

───────────────────────────────────────────────
✅ Summary
───────────────────────────────────────────────
Task 2 built the **service provider** (server).  
Task 3 built the **service requester** (client).  
Together they demonstrate complete client–server communication in ROS 2.
