import pyautogui
import time

pyautogui.moveTo(1000, 1000, duration=1)  # Move the mouse to (100, 100) over 1 second
time.sleep(5)  # Wait for 1 second
pyautogui.click()  # Click the mouse at the current position
time.sleep(5)  # Wait for 1 second
pyautogui.typewrite("Hello, World!")  # Type the text "Hello, World!"
time.sleep(5)  # Wait for 1 second
pyautogui.rightClick()  # Right-click the mouse at the current position
pyautogui.scroll(-500)  # Scroll up 500 units
time.sleep(10)
pyautogui.scroll(500)  