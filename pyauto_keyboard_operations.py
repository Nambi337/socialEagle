import pyautogui
import time
import pyscreeze
#pyautogui.typewrite("Hello, World!", interval=0.25)  # Type the text "Hello, World!"
#pyautogui.hotkey('ctrl', 'c')  # Press Ctrl + C to copy the selected text
#time.sleep(2)  # Wait for 2 seconds
#pyautogui.hotkey('cmd', 'v')  # Press Ctrl + V to paste the copied text
#pyautogui.hotkey('ctrl', 'a')  # Press Ctrl + A to select all text
#pyautogui.hotkey('ctrl', 'x')  # Press Ctrl + X to cut the selected text
#pyautogui.press('enter')  # Press Enter key
#pyautogui.keyDown('shift')  # Hold down the Shift key
#pyautogui.press('a')  # Press the 'A' key while Shift is held down (resulting in 'A')
#pyautogui.keyUp('shift')  # Release the Shift key       
#pyautogui.hotkey('ctrl', 'z')  # Press Ctrl + Z to undo the last actionHello, World!v
#pyautogui.typewrite("Hello, World is uppercase!", interval=0.25)  # Type the text "Hello, World!"

screenshot = pyautogui.screenshot()
screenshot.save("screenshot.png")  # Save the screenshot as "screenshot.png"
