import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from webdriver_manager.chrome import ChromeDriverManager

def scrape_imdb_2024():
    # Setup Chrome options
    chrome_options = Options()
    chrome_options.add_argument("--headless=new") 
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64)")
    
    # --- SPEED OPTIMIZATION 1 & 2: Eager loading and blocking images/CSS ---
    chrome_options.page_load_strategy = 'eager' 
    prefs = {
        "profile.managed_default_content_settings.images": 2,
        "profile.managed_default_content_settings.stylesheets": 2,
        "profile.default_content_setting_values.notifications": 2
    }
    chrome_options.add_experimental_option("prefs", prefs)

    print("Starting optimized ChromeDriver...")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    url = "https://www.imdb.com/search/title/?title_type=feature&release_date=2024-01-01,2024-12-31"
    
    TARGET_MOVIES = 2000 # Adjust this to the total number of movies you want
    
    try:
        print("Connecting to IMDb...")
        driver.get(url)
        
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".ipc-metadata-list-summary-item"))
        )
        print("Page loaded! Clicking '50 more' at high speed...")
        
        while True:
            # We use javascript to quickly count elements without bringing them into Python
            current_count = driver.execute_script("return document.querySelectorAll('.ipc-metadata-list-summary-item').length;")
            print(f"Currently loaded: {current_count} movies...")
            
            if current_count >= TARGET_MOVIES:
                print(f"Reached target of {TARGET_MOVIES} movies.")
                break
                
            try:
                # Scroll down
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                
                # Wait for button and click via JavaScript (fastest method)
                load_more_btn = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "button.ipc-see-more__button"))
                )
                driver.execute_script("arguments[0].click();", load_more_btn)
                
                WebDriverWait(driver, 10).until(
                    lambda d: d.execute_script("return document.querySelectorAll('.ipc-metadata-list-summary-item').length;") > current_count
                )
                
            except TimeoutException:
                print("No more '50 more' button found.")
                break
            except Exception as e:
                print(f"Pagination stopped: {e}")
                break

        print("\nExtracting data using JavaScript (Super Fast)...")
        # --- SPEED OPTIMIZATION 3: Extract everything at once using JS ---
        movies_data = driver.execute_script("""
            let data = [];
            let items = document.querySelectorAll('.ipc-metadata-list-summary-item');
            items.forEach(item => {
                let titleEl = item.querySelector('.ipc-title__text');
                let plotEl = item.querySelector('.ipc-html-content-inner-div');
                // Find the link attached to the movie title
                let linkEl = item.querySelector('a.ipc-title-link-wrapper') || item.querySelector('a');
                
                if(titleEl && plotEl) {
                    let titleText = titleEl.innerText;
                    let cleanTitle = titleText.includes('.') ? titleText.split('.').slice(1).join('.').trim() : titleText;
                    let movieUrl = linkEl ? linkEl.href : '';
                    
                    // Add the link to our dataset
                    data.push({
                        'Movie Name': cleanTitle, 
                        'Storyline': plotEl.innerText.trim(),
                        'IMDb Link': movieUrl
                    });
                }
            });
            return data;
        """)

    except Exception as e:
        print(f"\nAn error occurred: {e}")
        movies_data = []
    finally:
        driver.quit()
        
    # Save to CSV
    if movies_data:
        df = pd.DataFrame(movies_data).drop_duplicates(subset=['Movie Name']) 
        df.to_csv("imdb_2024_movies.csv", index=False, encoding='utf-8')
        print(f"\n✅ Success! Scraped {len(df)} unique movies quickly and saved to imdb_2024_movies.csv")
    else:
        print("\n❌ Failed to scrape any movies.")

if __name__ == "__main__":
    scrape_imdb_2024()
