import os
import shutil
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.select import Select
import time

# Set up Chrome options to define the download directory
options = webdriver.ChromeOptions()
prefs = {
    "download.default_directory": "/Users/GMCOC/Desktop/Daily_Jobs_Data_Bibb",
    "download.prompt_for_download": False,
    "directory_upgrade": True
}
options.add_experimental_option("prefs", prefs)

driver = webdriver.Chrome(options=options)

try:
    driver.get("https://jobseq.eqsuite.com/login")

    # ----- DO NOT MODIFY: Login -----
    username_field = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((By.NAME, "username"))
    )
    username_field.send_keys("YOUR_USERNAME_HERE")  # Replace with your login email
    next_button = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[type="submit"]'))
    )
    next_button.click()

    password_field = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((By.NAME, "password"))
    )
    password_field.send_keys("YOUR_PASSWORD_HERE")  # Replace with your password
    login_button = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[type="submit"]'))
    )
    login_button.click()
    # ---------------------------------

    time.sleep(5)

    # ----- DO NOT MODIFY: Navigate -----
    driver.get("https://jobseq.eqsuite.com/analytics/rti-job-postings")
    time.sleep(5)
    # -----------------------------------

    # ----- DO NOT MODIFY: Set Region -----
    region_button = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((By.NAME, "lookup-trigger-button"))
    )
    region_button.click()
    time.sleep(3)

    search_input = WebDriverWait(driver, 20).until(
        EC.presence_of_element_located(
            (
                By.CSS_SELECTOR,
                'input[aria-label="Search Input"][placeholder="Search Regions"]',
            )
        )
    )
    search_input.send_keys("Bibb County, Georgia")
    time.sleep(3)

    bibb_result = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable(
            (
                By.XPATH,
                "//p[contains(@class, 'title') and text()='Bibb County, Georgia']",
            )
        )
    )
    bibb_result.click()
    time.sleep(5)
    # -------------------------------------

    # ----- DO NOT MODIFY: Status + Region Totals -----
    status_dropdown = Select(driver.find_element(By.ID, ":queryType"))
    status_dropdown.select_by_value("CurrentActive")
    time.sleep(3)

    location_dropdown = Select(
        driver.find_element(By.XPATH, "//select[.//option[@value='Total']]")
    )
    location_dropdown.select_by_value("Total")
    time.sleep(5)
    # -------------------------------------------------

    # ===== Click the highest numeric 'button-link' (Active Job Ads) =====
    candidates = WebDriverWait(driver, 20).until(
        EC.presence_of_all_elements_located(
            (
                By.XPATH,
                "//button[contains(@class,'button-link') and normalize-space(string())!='']",
            )
        )
    )

    highest_el = None
    highest_val = -1
    for el in candidates:
        try:
            txt = el.text.strip().replace(",", "")
            if not txt.isdigit():
                continue
            val = int(txt)
            if val > highest_val:
                highest_val = val
                highest_el = el
        except Exception:
            continue

    if highest_el is None:
        raise Exception("No numeric button-link elements found to click.")

    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", highest_el)
    try:
        WebDriverWait(driver, 20).until(EC.element_to_be_clickable(highest_el)).click()
    except Exception:
        driver.execute_script("arguments[0].click();", highest_el)
    print("Popup should be open now")

    # ===== Click Export inside the Job Postings popup (modal-scoped) =====
    # Find the modal header by text
    modal_header = WebDriverWait(driver, 20).until(
        EC.visibility_of_element_located(
            (
                By.XPATH,
                "//*[self::h1 or self::h2 or self::h3]"
                "[contains(normalize-space(.), 'Job Postings')]",
            )
        )
    )

    # Click the Export button within the same modal container
    export_btn = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable(
            (
                By.XPATH,
                "("
                "//*[self::h1 or self::h2 or self::h3]"
                "[contains(normalize-space(.), 'Job Postings')]"
                "/ancestor::*[contains(@class,'dialog') or contains(@class,'panel') "
                "or contains(@class,'container') or contains(@class,'mdc') or contains(@class,'mat-')][1]"
                "//button[.//span[normalize-space()='Export']]"
                ")[1]",
            )
        )
    )
    try:
        export_btn.click()
    except Exception:
        driver.execute_script("arguments[0].click();", export_btn)
    print("Export menu opened (scoped to popup)")

    # ===== Click 'Excel' in the export menu =====
    excel_option = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable(
            (
                By.XPATH,
                "//span[@class='mat-mdc-menu-item-text' and normalize-space()='Excel']",
            )
        )
    )
    try:
        excel_option.click()
    except Exception:
        driver.execute_script("arguments[0].click();", excel_option)
    print("Excel export selected - download should start")
    
    # Wait for download to complete
    time.sleep(15)

    # Define paths for renaming
    download_dir = "/Users/GMCOC/Desktop/Daily_Jobs_Data_Bibb"
    initial_file = os.path.join(download_dir, "Job Posts.xlsx")
    date_str = datetime.now().strftime("%Y%m%d")

    # New filename with date
    new_file_name = f"{date_str}_Bibb_Jobs_Data.xlsx"
    new_file_path = os.path.join(download_dir, new_file_name)

    # Rename downloaded file
    if os.path.exists(initial_file):
        shutil.move(initial_file, new_file_path)
        print(f"File renamed to: {new_file_path}")
    else:
        print("Download failed or file not found")

except Exception as e:
    print(f"Error: {e}")
    import traceback

    traceback.print_exc()
finally:
    input("Press Enter to close browser...")
    driver.quit()