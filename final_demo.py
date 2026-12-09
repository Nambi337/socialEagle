import pyautogui
import time
import pyscreeze
import subprocess

from datetime import datetime

pyautogui.falsesafe = False  # Disable the fail-safe feature to prevent exceptions when moving the mouse to a corner
pyautogui.PAUSE = 0.5  # Set a pause of 0.5 seconds between PyAutoGUI actions

print("Chrome Browser Window:", pyautogui.getWindowsWithTitle("Google Chrome"))  # Print the list of windows with the title "Google Chrome"
time.sleep(1)  # Wait for 5 seconds

pyautogui.hotkey('win', 'r')
time.sleep(1)
pyautogui.write("chrome")  # Type "chrome" in the Run dialog
time.sleep(1)
pyautogui.press('enter')  # Press Enter to open Google Chrome
time.sleep(1)  # Wait for 5 seconds

print("chrome step 2")

chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"  # Path to the Google Chrome executable

# Replace "Profile 1" with the folder name shown under Profile Path at chrome://version
subprocess.Popen([chrome_path, "--profile-directory=Profile 2"])

time.sleep(1)  # Wait for 5 seconds

print("chrome step 3")
pyautogui.hotkey('ctrl', 'l')  # Open the address bar in Google Chrome
time.sleep(1)

print("chrome step 4")
pyautogui.write("https://www.kaitotech.com")  # Type the URL "https://www.google.com" in the address bar
time.sleep(1)

print("chrome step 5")
pyautogui.press('enter')  # Press Enter to navigate to the URL
print("copy website text")

pyautogui.hotkey('ctrl', 'a', interval=0.1)  # Select all text on the webpage
time.sleep(1)
pyautogui.hotkey('ctrl', 'c', interval=0.1)  # Copy the selected text to the clipboard
time.sleep(1)
print("copy website text data in text file ")
subprocess.Popen(["notepad.exe"])
# 2. Format today's date (e.g., "2026-12-10" or "10/12/2026")
today = datetime.now().strftime("%Y-%m-%d")

pyautogui.write(today, interval=0.1)  # Type "notepad" in the Run dialog
time.sleep(1)
pyautogui.hotkey('ctrl', 'v', interval=0.1  )  # Paste the copied text (for demonstration purposes)
time.sleep(1)