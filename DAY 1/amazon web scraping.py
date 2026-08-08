import pandas as pd
from bs4 import BeautifulSoup
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service)

base_adrs = "https://www.amazon.in"
url = "https://www.amazon.in/s?k=mobile+phone&rh=p_123%3A46655%257C559198%2Cp_n_g-1003492455111%3A81332996031&dc&crid=X8XGX6IOCZGG&qid=1785733578&rnid=91049095031&sprefix=mobile+phon%2Caps%2C322&ref=sr_nr_p_123_2&ds=v1%3AGZyhpHVQhZxoWkR%2BWfPUNpTKStmsykJVTUknFpq6I5s"
info = []
for i in range(5):
    driver.get(url)
    time.sleep(3)

    soup = BeautifulSoup(driver.page_source,"html.parser")

    prod = soup.find_all('a', {"class":"a-link-normal s-line-clamp-2 puis-line-clamp-3-for-col-4-and-8 s-link-style a-text-normal"})
    prod_url=[]
    for p in prod :
        prod_url.append(base_adrs+p.get("href"))


    for pr in prod_url:
        row = {}
        driver.get(pr)
        time.sleep(3)
        sp = BeautifulSoup(driver.page_source,"html.parser")
        table = sp.find('div',{"id":"productOverview_feature_div"})
        rows = table.find_all('tr')
        for r in rows :
            cols = r.find_all("td")

            key = cols[0].get_text(strip=True)
            value = cols[1].get_text(strip=True)

            row[key] = value
        info.append(row)
    next_btn =soup.find('a',{"class":"s-pagination-item s-pagination-next s-pagination-button s-pagination-button-accessibility s-pagination-separator"})
    url = base_adrs+next_btn.get('href')

df = pd.DataFrame(info)
df.to_csv("amazon_products.csv",index=False)

