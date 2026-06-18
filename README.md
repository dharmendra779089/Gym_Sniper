# 🍪 Cookie Clicker Automation Bot

A lightweight, automated Python script built with Selenium WebDriver that plays the classic web game [Cookie Clicker](https://ozh.github.io/cookieclicker/). 

This bot automatically clicks the giant cookie as fast as possible, handles the initial language selection, and intelligently purchases the most expensive available upgrades from the store every 5 seconds to maximize cookie production.

## ✨ Features

* **Infinite Auto-Clicking:** Clicks the "Big Cookie" continuously at high speeds.
* **Smart Purchasing:** Every 5 seconds, it scans the store and automatically buys the most expensive item you can currently afford.
* **Auto-Language Selection:** Detects and bypasses the initial English language selection screen so the game starts immediately.
* **Time-Limited Run:** Automatically stops playing after exactly 5 minutes and prints your final cookie count to the console.
* **Persistent Browser:** Uses Selenium's `detach` option to keep the browser window open even after the 5-minute script finishes.

## 🛠️ Prerequisites

To run this script, you will need:
* **Python 3.7 or higher** installed on your system.
* **Google Chrome** browser installed.
* An active internet connection.

*(Note: Because this uses Selenium 4, you do **not** need to manually download or configure a `chromedriver.exe`. The script handles the driver automatically.)*

## 🚀 Installation & Setup

1. **Create your project:** Make a new folder and save the python code as `main.py`.
2. **Open your terminal:** Navigate to your project folder using Command Prompt, Terminal, or VS Code's integrated terminal.
3. **Install the required library:** Run the following command to install Selenium:
   ```bash
   pip install selenium
   ```

## 🎮 How to Run

Execute the script from your terminal using Python:

```bash
python main.py
```

Sit back and watch the browser open and the game play itself!

## 🧠 How It Works (Under the Hood)

1. **Initialization:** The script configures a Chrome browser using `webdriver.ChromeOptions()` and navigates to the Cookie Clicker URL.
2. **Setup Phase:** It pauses using `sleep()` to allow the page elements to load, then searches for the `langSelect-EN` button to click it.
3. **The Game Loop:** An infinite `while True:` loop begins, continuously sending `.click()` commands to the giant cookie element.
4. **The Store Logic:** Using Python's `time()` module, the script tracks the seconds. Every 5 seconds, it:
   * Finds all store items matching the CSS selector `div[id^='product']`.
   * Reverses the list to check the most expensive items at the bottom first.
   * Checks the item's HTML class for the word `"enabled"` (meaning we have enough cookies to buy it).
   * Clicks the best available item and resets the 5-second timer.
5. **The Shutdown Logic:** Once the 5-minute total timer expires, the script breaks the loop, prints the final score to the terminal, and completes.

## ⚠️ Disclaimer

This script is meant for educational purposes to demonstrate basic web scraping, DOM interaction, and automation techniques using Python and Selenium.
