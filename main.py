import os
import time
import sys

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


STORE_URL = "https://store.wizardry.info/"

# Original free reward SKU
FREE_REWARD_SKU = "jp.co.drecom.wizardry.daphne.X_gem900010"

WAIT_TIMEOUT = 30


def main():

    # Get User ID from command-line argument or GitHub secret
    user_id = (
        sys.argv[1] if len(sys.argv) > 1
        else os.environ.get("WIZARDRY_USER_ID")
    )

    if not user_id:
        print("ERROR: No User ID provided.")
        print("Usage: python main.py YOUR_USER_ID")
        sys.exit(1)

    options = webdriver.ChromeOptions()

    options.add_argument("--headless")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")

    driver = None

    try:
        print("Starting Chrome...")

        driver = webdriver.Chrome(options=options)
        wait = WebDriverWait(driver, WAIT_TIMEOUT)

        print(f"Opening store: {STORE_URL}")

        driver.get(STORE_URL)

        # --------------------------------------------------
        # 1. GDPR CONSENT
        # --------------------------------------------------

        print("Checking GDPR consent...")

        try:
            reject_button = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.ID, "reject-button"))
            )

            reject_button.click()
            print("GDPR consent dismissed.")

        except TimeoutException:
            print("GDPR consent popup not found. Continuing.")

        # --------------------------------------------------
        # 2. USER ID LOGIN
        # --------------------------------------------------

        print("Waiting for User ID input...")

        user_id_field = wait.until(
            EC.element_to_be_clickable((
                By.XPATH,
                "//input[@placeholder='Enter your User ID' "
                "or @placeholder='Enter your user ID']"
            ))
        )

        user_id_field.clear()
        user_id_field.send_keys(user_id)

        print("User ID entered.")

        login_button = wait.until(
            EC.element_to_be_clickable((
                By.XPATH,
                "//button[@data-testid="
                "'fast-login-button-authorization-user-id']"
            ))
        )

        login_button.click()

        print("Login button clicked.")

        # --------------------------------------------------
        # 3. WAIT FOR FREE REWARD
        # --------------------------------------------------

        print("Waiting for free reward...")

        reward_locator = (
            By.XPATH,
            f"//button[@data-sku='{FREE_REWARD_SKU}']"
        )

        free_gems_button = wait.until(
            EC.presence_of_element_located(reward_locator)
        )

        # --------------------------------------------------
        # 4. CHECK IF ALREADY CLAIMED
        # --------------------------------------------------

        if not free_gems_button.is_enabled():

            print(
                "Free reward button is disabled. "
                "The reward was probably already claimed."
            )

            return

        # --------------------------------------------------
        # 5. CLAIM FREE REWARD
        # --------------------------------------------------

        print("Free reward available!")

        free_gems_button = wait.until(
            EC.element_to_be_clickable(reward_locator)
        )

        free_gems_button.click()

        print("Free reward button clicked.")

        # Wait for the claim action to be processed
        try:
            WebDriverWait(driver, 10).until(
                lambda d: not d.find_element(
                    *reward_locator
                ).is_enabled()
            )

            print("Reward button is now disabled.")

        except TimeoutException:
            print(
                "WARNING: Reward button did not become disabled. "
                "Please verify the claim in the store."
            )

        print("Collection process finished.")

    except Exception as e:

        print(f"ERROR: {type(e).__name__}: {e}")
        raise

    finally:

        if driver is not None:

            print("Closing Chrome...")
            driver.quit()


if __name__ == "__main__":
    main()

