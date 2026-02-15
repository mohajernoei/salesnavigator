import time
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, ElementClickInterceptedException

# --- CONFIGURATION ---
TARGET_URL = "https://www.linkedin.com/sales/search/company?savedSearchId=1978942450"
ITEMS_TO_PROCESS = 25

# --- XPATHS ---
# This is the "Saved" button that opens the menu
XPATH_TRIGGER_TEMPLATE = "/html/body/main/div[1]/div[2]/div[2]/div[2]/ol/li[{}]/div/div/div[2]/div[2]/ul/li[1]/div/button"


def setup_driver():
    chrome_options = Options()
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    chrome_options.add_argument("--start-maximized")
    driver = webdriver.Chrome(options=chrome_options)
    return driver


def main_loop():
    driver = setup_driver()

    try:
        driver.get(TARGET_URL)
        print("\n" + "=" * 40)
        print("--- ACTION REQUIRED ---")
        print("1. Log in manually.")
        print("2. Navigate to your list.")
        print("3. Ensure the browser is MAXIMIZED and VISIBLE.")
        print("=" * 40 + "\n")
        input(">>> Press ENTER here when ready... <<<")

        print("Starting Keyboard Automation Sequence...")

        while True:
            for i in range(1, ITEMS_TO_PROCESS + 1):
                print(f"Processing Row #{i}...")

                try:
                    # --- STEP 1: Click the Trigger (Saved button) ---
                    xpath_trigger = XPATH_TRIGGER_TEMPLATE.format(i)

                    # Wait for button
                    trigger_btn = WebDriverWait(driver, 5).until(
                        EC.presence_of_element_located((By.XPATH, xpath_trigger))
                    )

                    # Scroll gently
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center', inline: 'nearest'});",
                                          trigger_btn)
                    time.sleep(0.5)
                    # Click to open menu
                    try:
                        trigger_btn.click()
                    except ElementClickInterceptedException:
                        driver.execute_script("arguments[0].click();", trigger_btn)

                    driver.execute_script("window.scrollBy(0, window.innerHeight);")###

                    time.sleep(1.0)  # Wait for menu to fully render

                    # --- STEP 2: Keyboard Sequence (Up -> Enter -> Enter) ---
                    # We use ActionChains to send keys to the "active" element (the open menu)
                    actions = ActionChains(driver)

                    # 1. Hit Up Arrow (Navigate to bottom item, usually 'Unsave')
                    actions.send_keys(Keys.ARROW_UP)
                    actions.perform()
                    time.sleep(0.5)  # Short pause for UI highlight

                    # 2. Hit Enter (Select the item)
                    actions.send_keys(Keys.ENTER)
                    actions.perform()
                    time.sleep(0.8)  # Wait for potential confirmation modal

                    actions.send_keys(Keys.TAB)
                    actions.send_keys(Keys.TAB)
                    actions.send_keys(Keys.TAB)
                    actions.send_keys(Keys.TAB)
                    actions.send_keys(Keys.TAB)
                    # 3. Hit Enter Again (Confirm action)
                    actions.send_keys(Keys.ENTER)
                    actions.send_keys(Keys.END)

                    actions.perform()

                    print(f"   -> [✓] Sequence complete for Row {i}")

                    # Random human pause
                    time.sleep(random.uniform(1.0, 2.0))

                except TimeoutException:
                    print(f"   -> [!] Row {i} not found (End of list or loading error)")
                except Exception as e:
                    print(f"   -> [!] Error on Row {i}: {e}")
                    # Safety net: hit escape to close any lingering menus
                    ActionChains(driver).send_keys(Keys.ESCAPE).perform()

            print("Batch complete. Refreshing page...")
            driver.refresh()
            time.sleep(5)

    except KeyboardInterrupt:
        print("\nScript stopped by user.")
    finally:
        driver.quit()


if __name__ == "__main__":
    main_loop()