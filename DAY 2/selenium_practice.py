import pandas as pd
from bs4 import BeautifulSoup
import time
from selenium import webdriver
from selenium.webdriver import Keys
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By



service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service)

url = "https://www.google.com"

driver.get(url)
WebDriverWait(driver,30).until(EC.presence_of_element_located((By.CLASS_NAME,"gLFyf")))


search_btn = driver.find_element(By.CLASS_NAME,"gLFyf")
search_btn.click()
search_btn.clear()
search_btn.send_keys("top Python tutorials")
search_btn.send_keys(Keys.RETURN)
WebDriverWait(driver,30).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[jsname="haAclf"]')))
data = []
for i in range(3):

    # scraping content
    soup = BeautifulSoup(driver.page_source,"html.parser")
    title =soup.find_all("h3",{"class":"LC20lb MBeuO DKV0Md",})
    href  =soup.find_all("a",{"jsname":"UWckNb","class":"zReHs"})


    for t,f in zip(title,href):
        dic = {"title": t.text, "url": f.get('href')}
        if len(data)<10:
            data.append(dic)
        # print(t.text,f.get('href'))

    x = 0
    y = 500
    for i in range(5):
        driver.execute_script("window.scrollTo("+str(x)+", "+str(y)+");")
        x = y
        y = y + 500

        time.sleep(3)


    next_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CLASS_NAME, "DHTy1e"))
            )
    driver.execute_script("arguments[0].click();", next_button)

data = pd.DataFrame(data)
data.to_csv("top_10_google_results.csv",index=False)
