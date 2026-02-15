import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, StaleElementReferenceException

# --- 1. CONFIGURATION (EDIT THESE) ---
LOAD_TARGET = 2000  # The script will scroll until it finds at least this many
WITHDRAW_COUNT = 1000  # It will then withdraw this many, starting from the oldest (bottom)

# --- 2. INTERNAL SETTINGS ---
SCROLL_PAUSE = 0.5  # Speed of the "PageDown" simulation
STABILITY_TIMEOUT = 10  # Stop loading if no new items appear for this many seconds

# --- 3. LOCATORS ---
TARGET_URL = "https://www.linkedin.com/mynetwork/invitation-manager/sent/"

# Matches the Withdraw button in the list (The initial click)
X_WITHDRAW_ROW_BTN = "//button[descendant::span[normalize-space()='Withdraw'] or normalize-space()='Withdraw']"

# Matches the "Load more" button if it appears
X_LOAD_MORE_BTN = "//button[descendant::span[normalize-space()='Show more results'] or descendant::span[normalize-space()='Load more']]"

# --- UPDATED LOCATOR: The specific confirmation button span you requested ---
# We look for the span, but we will click it (or its parent) to finalize.
X_CONFIRM_SPECIFIC = "/html/body/div/dialog/div/div/div/div/div/div/button/span"


def wait_for_manual_login(driver):
    """Pauses to allow user to log in and navigate."""
    driver.get(TARGET_URL)
    print("--- ACTION REQUIRED ---")
    print("1. Log in to LinkedIn in the browser window.")
    print("2. Ensure you are on the 'Sent' invitations page.")
    input("3. Press ENTER here in the console to start the automation...")


def safe_js_click(driver, element):
    """Clicks using JavaScript (works when minimized)."""
    driver.execute_script("arguments[0].click();", element)


def load_invitations(driver):
    """
    Simulates holding PageDown by repeatedly scrolling via JS.
    Stops when LOAD_TARGET is reached or the list ends.
    """
    print(f"\n>>> Starting Load Phase. Target: {LOAD_TARGET} invitations.")
    print(">>> Browser can be minimized now.")

    last_count = 0
    stable_start = time.time()

    while True:
        # 1. Simulate "Holding PageDown"
        driver.execute_script("window.scrollBy(0, window.innerHeight);")
        time.sleep(SCROLL_PAUSE)

        # 2. Click "Load More" if it exists
        try:
            load_more = driver.find_elements(By.XPATH, X_LOAD_MORE_BTN)
            if load_more and load_more[0].is_displayed():
                safe_js_click(driver, load_more[0])
                time.sleep(1)
        except:
            pass

        # 3. Check Count
        buttons = driver.find_elements(By.XPATH, X_WITHDRAW_ROW_BTN)
        current_count = len(buttons)

        if current_count != last_count:
            print(f"Loaded: {current_count}/{LOAD_TARGET}")
            last_count = current_count
            stable_start = time.time()

        if current_count >= LOAD_TARGET:
            print(f">>> Target reached ({current_count}). Stopping load.")
            break

        if time.time() - stable_start > STABILITY_TIMEOUT:
            print(f">>> List stabilized (end of sent items). Final count: {current_count}")
            break


def withdraw_process(driver):
    """
    Withdraws 'WITHDRAW_COUNT' items starting from the LAST one on the page.
    """
    print(f"\n>>> Starting Withdraw Phase. To withdraw: {WITHDRAW_COUNT}")
    wait = WebDriverWait(driver, 5)

    count = 0
    for i in range(WITHDRAW_COUNT):
        try:
            # 1. Get all row buttons
            buttons = driver.find_elements(By.XPATH, X_WITHDRAW_ROW_BTN)
            if not buttons:
                print("No buttons found. List empty.")
                break

            # 2. Target the LAST button
            target_btn = buttons[-1]

            # 3. Click Withdraw (List View)
            safe_js_click(driver, target_btn)

            # 4. Handle Popup Confirmation (Updated Logic)
            try:
                # We wait for the specific span you identified to exist in the DOM
                confirm_element = wait.until(EC.presence_of_element_located((By.XPATH, X_CONFIRM_SPECIFIC)))

                # We click it using JS (this will bubble up to the button if the span itself isn't the trigger)
                safe_js_click(driver, confirm_element)

            except TimeoutException:
                # Fallback: Sometimes the layout shifts, try a generic "Withdraw" in dialog search if specific fails
                print("Specific XPath not found, trying generic fallback...")
                fallback_xpath = "//div[@role='dialog']//button[.//span[text()='Withdraw']]"
                confirm_element = wait.until(EC.presence_of_element_located((By.XPATH, fallback_xpath)))
                safe_js_click(driver, confirm_element)

            # 5. Wait for UI to update
            time.sleep(1.5)

            count += 1
            print(f"Withdrawn: {count}/{WITHDRAW_COUNT}")

        except (TimeoutException, StaleElementReferenceException):
            print(f"Retrying item {count + 1} due to UI lag...")
            time.sleep(2)
        except Exception as e:
            print(f"Error on item {count + 1}: {e}")
            break


def main():
    driver = webdriver.Chrome()
    try:
        wait_for_manual_login(driver)
        load_invitations(driver)
        withdraw_process(driver)
        print("\n>>> Operation Complete.")
    finally:
        time.sleep(5)
        driver.quit()


if __name__ == "__main__":
    main()