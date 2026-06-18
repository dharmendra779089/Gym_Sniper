# Import the main webdriver tool that lets Python control the Chrome browser.
from selenium import webdriver

# Import 'By', which helps us locate elements on the webpage (like by ID, Class, or XPath).
from selenium.webdriver.common.by import By

# Import 'WebDriverWait', which allows the script to pause and wait for specific things to happen before moving on.
from selenium.webdriver.support.ui import WebDriverWait

# Import 'expected_conditions' (renamed as 'ec' for short) to define WHAT we are waiting for (like a button becoming clickable).
from selenium.webdriver.support import expected_conditions as ec

# Import specific error types so our script can recognize and handle them if they happen without crashing entirely.
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Import 'os' to help Python interact with your computer's file system (used here to save your Chrome profile).
import os

# Import 'time' to allow us to force the script to pause for a specific number of seconds.
import time

# --- SETUP YOUR ACCOUNT CREDENTIALS ---
# Store your email address in a variable to use later.
ACCOUNT_EMAIL = "dk@gmail.com"

# Store your password in a variable to use later.
ACCOUNT_PASSWORD = "dk9576"

# Store the exact web address of the gym booking site we want to visit.
GYM_URL = "https://appbrewery.github.io/gym/"

# --- SETUP BROWSER OPTIONS ---
# Create a bundle of settings for the Chrome browser.
chrome_options = webdriver.ChromeOptions()

# Tell Selenium to NOT close the browser window automatically when the script finishes. (Keep it detached).
chrome_options.add_experimental_option("detach", True)

# Create a path on your computer for a custom Chrome profile folder. This helps save cookies so you don't have to log in every time.
# os.getcwd() gets your current folder, and we add a new folder named "chrome_profile" to it.
user_data_dir = os.path.join(os.getcwd(), "chrome_profile")

# Add this custom profile folder to our Chrome settings.
chrome_options.add_argument(f"--user-data-dir={user_data_dir}")

# Start the actual Chrome browser robot, handing it the settings we just defined.
driver = webdriver.Chrome(options=chrome_options)

# Create a "wait" object. This tells Selenium: "If you can't find something instantly, keep looking for up to 2 seconds before giving up."
wait = WebDriverWait(driver, 2)

# Tell the browser to navigate to the gym website.
driver.get(GYM_URL)


# --- DEFINE HELPER FUNCTIONS ---

# Define a function called 'retry' that tries to run a piece of code multiple times if it fails due to network lag.
# It takes a function ('func'), a maximum number of tries ('retries', default 7), and a name ('description').
def retry(func, retries=7, description=None):
    # Start a loop that will run a specific number of times (from 0 up to the number of retries).
    for i in range(retries):
        # Print a message to the console telling us which attempt we are currently on.
        print(f"Trying {description}. Attempt: {i + 1}")
        
        # 'try' means Python will attempt the code below. If it crashes, it drops down to the 'except' block.
        try:
            # Try to run the function we passed in. If it succeeds, 'return' the result and exit this retry loop.
            return func()
            
        # If running the function caused a 'TimeoutException' (meaning it took too long or failed)...
        except TimeoutException:
            # Check if this was our very last attempt (i == retries - 1).
            if i == retries - 1:
                # If it was the last attempt, give up and 'raise' the error, crashing the script.
                raise
            # If we still have attempts left, pause the script for 1 second before trying again.
            time.sleep(1)


# Define a function to handle the entire login process.
def login():
    # Wait up to 2 seconds until the element with ID "login-button" is fully loaded and clickable, then save it to a variable.
    login_btn = wait.until(ec.element_to_be_clickable((By.ID, "login-button")))
    # Click that login button.
    login_btn.click()

    # Wait until the email input box actually appears on the screen.
    email_input = wait.until(ec.presence_of_element_located((By.ID, "email-input")))
    # Clear any text that might already be in the email box.
    email_input.clear()
    # Type your email address into the box.
    email_input.send_keys(ACCOUNT_EMAIL)

    # Find the password input box.
    password_input = driver.find_element(By.ID, "password-input")
    # Clear any text already in the password box.
    password_input.clear()
    # Type your password into the box.
    password_input.send_keys(ACCOUNT_PASSWORD)

    # Find the final submit button to log in.
    submit_btn = driver.find_element(By.ID, "submit-button")
    # Click the submit button.
    submit_btn.click()

    # Wait until the element with ID "schedule-page" appears, proving we successfully logged in and moved to the next page.
    wait.until(ec.presence_of_element_located((By.ID, "schedule-page")))


# Define a function to click a specific booking button safely.
def book_class(booking_button):
    # --- THIS IS THE FIX FOR THE INTERCEPTED CLICK ERROR ---
    # Run Javascript inside the browser to forcefully scroll the page so the button is exactly in the center of the screen.
    # This prevents the sticky navigation bar at the top from covering the button.
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", booking_button)
    
    # Pause for half a second to allow the smooth scrolling animation to finish moving the page.
    time.sleep(0.5)
    
    # Now that the button is safely in the clear, click it.
    booking_button.click()
    
    # --- THIS IS THE FIX FOR THE WAITLIST TIMEOUT BUG ---
    # Wait until the button's text physically changes to either "Booked" OR "Waitlisted" to confirm the action worked.
    wait.until(lambda d: booking_button.text == "Booked" or booking_button.text == "Waitlisted")


# --- START EXECUTING THE SCRIPT ---

# Run our 'login' function, but wrap it inside our 'retry' function just in case the website loads slowly.
retry(login, description="login")

# Find EVERY class card on the page by looking for divs whose IDs start with 'class-card-'. Save them as a list.
class_cards = driver.find_elements(By.CSS_SELECTOR, "div[id^='class-card-']")

# Create counters starting at 0 to keep track of our progress.
booked_count = 0
waitlist_count = 0
already_booked_count = 0

# Create an empty list to store the names of the classes we process.
processed_classes = []

# Start a loop to check every single class card we found on the page, one by one.
for card in class_cards:
    # Look UP the HTML tree from the card to find the container showing what day of the week this class is on.
    day_group = card.find_element(By.XPATH, "./ancestor::div[contains(@id, 'day-group-')]")
    # Get the text of the header (h2) for that day group (e.g., "Tuesday, June 23").
    day_title = day_group.find_element(By.TAG_NAME, "h2").text

    # Check if the day text contains the letters "Tue" or "Thu".
    if "Tue" in day_title or "Thu" in day_title:
        # If it is Tuesday or Thursday, find the paragraph showing the class time and get its text.
        time_text = card.find_element(By.CSS_SELECTOR, "p[id^='class-time-']").text
        
        # Check if the time text contains exactly "6:00 PM".
        if "6:00 PM" in time_text:
            # If it is 6 PM, find the name of the class (e.g., "Spin") and get its text.
            class_name = card.find_element(By.CSS_SELECTOR, "h3[id^='class-name-']").text
            
            # Find the specific booking button inside this card.
            button = card.find_element(By.CSS_SELECTOR, "button[id^='book-button-']")
            
            # Combine the class name and day into a nice string for printing to our console.
            class_info = f"{class_name} on {day_title}"

            # Check if the button already says "Booked".
            if button.text == "Booked":
                # Print a message saying we already have it.
                print(f"✓ Already booked: {class_info}")
                # Add 1 to our "already booked" counter.
                already_booked_count += 1
                # Add a record to our list of processed classes.
                processed_classes.append(f"[Booked] {class_info}")
                
            # Check if the button already says "Waitlisted".
            elif button.text == "Waitlisted":
                # Print a message.
                print(f"✓ Already on waitlist: {class_info}")
                # Add 1 to our counter.
                already_booked_count += 1
                # Add a record.
                processed_classes.append(f"[Waitlisted] {class_info}")
                
            # Check if the button says "Book Class" (meaning it is open and available).
            elif button.text == "Book Class":
                # Run our 'book_class' function wrapped in the 'retry' function to safely click it.
                # We use 'lambda' to pass the specific 'button' variable into the function.
                retry(lambda: book_class(button), description="Booking")
                # Print success message.
                print(f"✓ Successfully booked: {class_info}")
                # Add 1 to our success counter.
                booked_count += 1
                # Add record.
                processed_classes.append(f"[New Booking] {class_info}")
                # Pause briefly before trying to book the next one so we don't spam the server.
                time.sleep(0.5)
                
            # Check if the button says "Join Waitlist" (meaning the class is full but we can queue up).
            elif button.text == "Join Waitlist":
                # Run the 'book_class' function safely via retry to click it.
                retry(lambda: book_class(button), description="Waitlisting")
                # Print success message.
                print(f"✓ Joined waitlist for: {class_info}")
                # Add 1 to waitlist counter.
                waitlist_count += 1
                # Add record.
                processed_classes.append(f"[New Waitlist] {class_info}")
                # Pause briefly.
                time.sleep(0.5)

# --- VERIFY BOOKINGS ---

# Calculate the total number of classes we should have interacted with.
total_booked = already_booked_count + booked_count + waitlist_count

# Print summary headers to the console.
print(f"\n--- Total Tuesday/Thursday 6pm classes: {total_booked} ---")
print("\n--- VERIFYING ON MY BOOKINGS PAGE ---")

# Define a function to navigate to the user's booking profile.
def get_my_bookings():
    # Wait until the link to "My Bookings" is clickable, then save it.
    my_bookings_link = wait.until(ec.element_to_be_clickable((By.ID, "my-bookings-link")))
    # Click the link to navigate.
    my_bookings_link.click()
    
    # Wait until the new page loads, confirmed by the presence of the "my-bookings-page" element.
    wait.until(ec.presence_of_element_located((By.ID, "my-bookings-page")))

    # Find every card on this new page that represents a saved booking.
    cards = driver.find_elements(By.CSS_SELECTOR, "div[id*='card-']")

    # If the list 'cards' is completely empty...
    if not cards:
        # Force an error because the page probably didn't load properly.
        raise TimeoutException("No booking cards found - page may not have loaded")
        
    # Return the list of found cards back to the main script.
    return cards


# Run the 'get_my_bookings' navigation function inside our retry wrapper to handle slow loading.
all_cards = retry(get_my_bookings, description="Get my bookings")

# Create a counter to track how many of our specific classes we verify.
verified_count = 0

# Loop through every booking card found on the user's profile.
for card in all_cards:
    try:
        # Look for a paragraph element containing the bolded text "When:" to extract the date/time.
        when_paragraph = card.find_element(By.XPATH, ".//p[strong[text()='When:']]")
        # Save the text inside that paragraph.
        when_text = when_paragraph.text

        # Check if the date text contains Tuesday or Thursday AND 6:00 PM.
        if ("Tue" in when_text or "Thu" in when_text) and "6:00 PM" in when_text:
            # If it matches, find the name of the class (the header tag).
            class_name = card.find_element(By.TAG_NAME, "h3").text
            # Print that we verified it exists.
            print(f"  ✓ Verified: {class_name}")
            # Add 1 to our verified counter.
            verified_count += 1
            
    # If a card doesn't have a "When:" text block, it will throw an error. Catch it here.
    except NoSuchElementException:
        # 'pass' means do nothing, just ignore the error and move to the next card.
        pass

# Print the final results of the verification to the console.
print(f"\n--- VERIFICATION RESULT ---")
print(f"Expected: {total_booked} bookings")
print(f"Found: {verified_count} bookings")

# Check if our expected count matches what we actually found on the profile page.
if total_booked == verified_count:
    # If they match, print success!
    print("✅ SUCCESS: All bookings verified!")
else:
    # If they don't match, print a warning with the difference.
    print(f"❌ MISMATCH: Missing {total_booked - verified_count} bookings")