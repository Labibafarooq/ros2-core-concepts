Task 1 – Define a custom service

Created a custom service file named BookLookup.srv inside srv/.
Request: string title
Response: bool available, string location

Verified with:
$ colcon build --packages-select week2_exercise
$ source install/setup.bash
$ ros2 interface show week2_exercise/srv/BookLookup

Output:
string title
---
bool available
string location

