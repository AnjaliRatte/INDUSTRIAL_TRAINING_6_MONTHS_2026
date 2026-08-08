import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
from selenium.common.exceptions import TimeoutException
from webdriver_manager.chrome import ChromeDriverManager

service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service)

url = "https://www.google.com/search?q=salons+near+me&udm=1"
data = []

driver.get(url)

# Wait for initial cards to load
WebDriverWait(driver, 20).until(
    EC.presence_of_all_elements_located((By.CLASS_NAME, "rllt__details")
))

while True:
    print("Scraping current page...")
    cards = driver.find_elements(By.CLASS_NAME, "rllt__details")
    total = len(cards)
    print("Number of cards found:", total)

    for i in range(total):
        info = {}

        # Re-query elements on each iteration to prevent StaleElementReferenceException
        cards = driver.find_elements(By.CLASS_NAME, "rllt__details")
        current_card = cards[i]

        try:
            name = current_card.find_element(By.CLASS_NAME, "dbg0pd").text
        except Exception:
            continue

        # Scroll card into view
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", current_card)

        # FIX: Use JavaScript click directly to bypass element interception
        driver.execute_script("arguments[0].click();", current_card)

        # Wait for side panel title to update
        try:
            WebDriverWait(driver, 10).until(
                lambda d: d.find_element(By.XPATH, "//h2[@data-attrid='title']").text.strip() == name
            )
        except TimeoutException:
            pass

        # Parse current side panel DOM
        soup = BeautifulSoup(driver.page_source, "html.parser")
        info["Name"] = name

        # Review counts
        try:
            info["Review Counts"] = soup.find("div", {"class": "leIgTe"}).text
        except AttributeError:
            try:
                info["Review Counts"] = soup.find("span", {"class": "RDApEe YrbPuc"}).text
            except AttributeError:
                info["Review Counts"] = "na"

        # Ratings
        try:
            info["Ratings"] = soup.find("div", {"class": "rGaJuf"}).text
        except AttributeError:
            try:
                info["Ratings"] = soup.find("span", {"class": "yi40Hd YrbPuc"}).text
            except AttributeError:
                info["Ratings"] = "na"

        # Contact
        contacts = soup.find_all("div", class_="C9waJd")
        info["Contact"] = "na"
        for c in contacts:
            text = c.text.strip()
            if text.replace(" ", "").replace("-", "").isdigit():
                info["Contact"] = text
                break

        # Address
        try:
            info["Address"] = soup.find("span", {"class": "C1cKff"}).text
        except AttributeError:
            try:
                info["Address"] = soup.find("div", {"class": "zloOqf gXpTGd vk_gy"}).text
            except AttributeError:
                info["Address"] = "na"

        data.append(info)
        print(f"[{i+1}/{total}] Scraped:", info)

    # -----------------------------
    # NEXT PAGE NAVIGATION
    # -----------------------------
    try:
        print("Going to next page...")
        old_card = driver.find_elements(By.CLASS_NAME, "rllt__details")[0]

        next_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//a[@id='pnnext'] | //div[@aria-label='Next']"))
        )
        driver.execute_script("arguments[0].click();", next_button)

        WebDriverWait(driver, 10).until(EC.staleness_of(old_card))
        WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((By.CLASS_NAME, "rllt__details"))
        )

    except TimeoutException:
        print("No more pages found.")
        break

# Save CSV
df = pd.DataFrame(data)
df.to_csv("salon_info.csv", index=False)

print("\nScraping completed!")
print("Total records saved:", len(data))
driver.quit()