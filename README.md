 # ASCII Human Eye (Pygame)

> **Made by GLACIALR**

Real-time interactive animation of a human eye rendered with ASCII characters in Python and Pygame. It features fast cursor tracking, reactions to quick mouse movements, automatic and click-triggered blinking, thick tears with micro-glints while holding `SPACE`, gradual redness while crying, a relief blink on release, a toggleable HUD (`H`), a **Made by GLACIALR** intro sequence, progressive eye reveal, and a smooth fade-out quit with `ESC`.

## Requirements & Recommended Version

* **Python 3.13** (recommended for smooth compatibility with `pygame`).
* **Pip** and the **`pygame`** package.

## Installing Pygame

Open your terminal or command prompt and run the command for your setup:

* **Standard installation:**
  `pip install pygame`

* **Targeting Python 3.13 (Windows with the `py` launcher):**
  `py -3.13 -m pip install pygame`

* **Linux or macOS with `pip3` or explicit Python 3.13:**
  `pip3 install pygame`
  `python3.13 -m pip install pygame`

## Running the Animation

Save the script (for example, as `ascii_eye.py`), open a terminal in that folder, and run it:

* **Standard execution:**
  `python ascii_eye.py`

* **With explicit Python 3.13 (Windows / Linux / macOS):**
  `py -3.13 ascii_eye.py`
  `python3.13 ascii_eye.py`

On startup, a ~2-second intro appears on a black background displaying **Made by GLACIALR**, followed by the progressive appearance of the skin, eyebrow, and eye.

## Controls & Interactions Guide

* **Move the eye:** move the mouse cursor across the window so the iris and gaze follow with inertia. Fast cursor movements trigger a subtle surprise/widening effect or quick blink and adjust the pupil.
* **Blink:** left-click anywhere in the window to trigger a blink right away (periodic automatic blinks also occur).
* **Cry:** hold down the **`SPACE`** key to make the eye look more watery, gradually redden, and shed thick tears with occasional micro-glints. Releasing **`SPACE`** stops new tears and triggers a relief blink.
* **Show or hide the legend (HUD):** press **`H`** to toggle the control hint in the bottom-left corner on or off.
* **Exit the window:** press **`ESC`** to trigger the smooth fade-to-black exit with **Made by GLACIALR**, or close the window directly using its close button.
