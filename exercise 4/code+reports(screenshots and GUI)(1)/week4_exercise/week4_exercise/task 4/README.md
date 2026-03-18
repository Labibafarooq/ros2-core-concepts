✅ README.md – Task 4 

# Week 4 – Task 4: Debugging Misconfigured Frames 
 
This task explores how TF errors arise from frame misconfiguration and how to detect / fix them. 
 
## 🧩 Misconfig 1 – Wrong Parent Frame 
- **Change:** `msg.header.frame_id = 'world'` (instead of `base_link`) 
- **Result:** TF tree splits into two roots: `world→base_link` and `world→sensor_frame`. 
- **Symptoms:**   
  - Pose listener warnings `Exact transform not available`   
  - Large Δ times in feedback   
  - `tf2_echo base_link sensor_frame` fails   
- **Fix:** Restore `msg.header.frame_id = 'base_link'`. 
 
## 🔄 Misconfig 2 – Swapped Parent/Child Frames 
- **Change:**   
  ```python 
  msg.header.frame_id = 'sensor_frame' 
  msg.child_frame_id  = 'base_link' 
  

    Result: Breaks chain world→base_link→sensor_frame; listener cannot resolve any transform. 

    Symptoms: 

    [MISCONFIG2] … sensor_frame->base_link 

    Publishing WRONG TF sensor_frame -> base_link 

    Listener: Transform not available (even latest) 

    Fix: Swap back to base_link → sensor_frame. 

📚 Concepts Reinforced 

Topic 
	

Key Point 

TF tree integrity 
	

Always one unique parent per frame; no loops allowed. 

/tf_static vs /tf 
	

Static = latched (once), Dynamic = continuous (stream). 

Debug Tools 
	

tf2_echo, view_frames, listener logs. 

✅ After fixing both misconfigs, the correct tree world → base_link → sensor_frame is restored and all warnings disappear. 

 
