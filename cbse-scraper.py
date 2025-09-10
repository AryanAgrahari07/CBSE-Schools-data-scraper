import time
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# Setup Chrome
options = ChromeOptions()
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

# Global data storage
all_data = []

def save_master_file():
    """Save all collected data to master file"""
    if all_data:
        df = pd.DataFrame(all_data).fillna("")
        df.drop_duplicates(inplace=True)
        filename = f"CBSE_Schools_Master_{int(time.time())}.xlsx"
        df.to_excel(filename, index=False)
        print(f"💾 Master file saved: {filename} ({len(df)} schools)")

def extract_table_data():
    """Extract data from the main schools table"""
    soup = BeautifulSoup(driver.page_source, "html.parser")
    table = soup.find("table", {"id": "myTable"})
    
    if not table:
        return []
    
    schools_data = []
    rows = table.find("tbody").find_all("tr")
    
    for row in rows:
        cells = row.find_all("td")
        if len(cells) >= 7:  # Ensure we have all required columns
            
            # Extract S No
            s_no = cells[0].get_text(strip=True)
            
            # Extract Affiliation Number
            aff_no = cells[1].get_text(strip=True)
            
            # Extract State & District
            state_district_html = cells[2].decode_contents()
            state = ""
            district = ""
            if "<b>State : </b>" in state_district_html:
                state = state_district_html.split("<b>State : </b>")[1].split("<br>")[0].strip()
            if "<b>District : </b>" in state_district_html:
                district = state_district_html.split("<b>District : </b>")[1].strip()
            
            # Extract Status
            status = cells[3].get_text(strip=True)
            
            # Extract School Name and Head Name
            school_head_html = cells[4].decode_contents()
            school_name = ""
            head_name = ""
            if "<b>Name : </b>" in school_head_html:
                school_name = school_head_html.split("<b>Name : </b>")[1].split("<br>")[0].strip()
            if "<b>Head/Principal Name: </b>" in school_head_html:
                head_name = school_head_html.split("<b>Head/Principal Name: </b>")[1].strip()
            
            # Extract Address and Website
            address_html = cells[5].decode_contents()
            address = ""
            website = ""
            if "<b>Address : </b>" in address_html:
                address_part = address_html.split("<b>Address : </b>")[1]
                if "<br>" in address_part:
                    address = address_part.split("<br>")[0].strip()
                else:
                    address = address_part.strip()
            if "<b>Website : </b>" in address_html:
                website = address_html.split("<b>Website : </b>")[1].strip()
            
            # Create school record
            school_record = {
                "S_No": s_no,
                "Affiliation_No": aff_no,
                "State": state,
                "District": district,
                "Status": status,
                "School_Name": school_name,
                "Head_Principal_Name": head_name,
                "Address": address,
                "Website": website
            }
            
            schools_data.append(school_record)
    
    return schools_data

def loadpage():
    """Load SARAS search page fresh"""
    driver.get("https://saras.cbse.gov.in/saras/AffiliatedList/ListOfSchdirReport")
    print("Page title:", driver.title)

    # Wait until preloader overlay disappears
    WebDriverWait(driver, 20).until(
        EC.invisibility_of_element_located((By.ID, "pre-load"))
    )

    # Click State-wise radio
    state_radio = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((By.ID, "SearchMainRadioState_wise"))
    )
    driver.execute_script("arguments[0].click();", state_radio)

    # Wait until State dropdown appears
    WebDriverWait(driver, 20).until(
        EC.presence_of_element_located((By.ID, "State"))
    )


# Start scraping
loadpage()

# Get list of states
states_dropdown = Select(WebDriverWait(driver, 20).until(
    EC.presence_of_element_located((By.ID, "State"))
)).options

for i in range(1, len(states_dropdown)):   # skip "--Select--"
    # Save master file before starting new state (except first)
    if i > 1:
        save_master_file()
    
    # Re-fetch state dropdown fresh
    states_dropdown = WebDriverWait(driver, 20).until(
        EC.presence_of_element_located((By.ID, "State"))
    )
    state_select = Select(states_dropdown)
    state_option = state_select.options[i]

    state_name = state_option.text.strip().replace(" ", "_")
    state_value = state_option.get_attribute("value")

    if not state_value or state_value == "0":
        continue

    print(f"\n🏛 Starting state: {state_name}")

    # Select state
    driver.execute_script(
        "arguments[0].value = arguments[1]; arguments[0].dispatchEvent(new Event('change'));",
        states_dropdown,
        state_value
    )
    time.sleep(2)

    # --- DISTRICT LOOP ---
    j = 1
    while True:
        district_dropdown = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.ID, "District"))
        )
        district_select = Select(district_dropdown)
        district_options = district_select.options

        if j >= len(district_options):   # ✅ prevent IndexError
            break

        current_option = district_options[j]
        district_name = current_option.text.strip().replace(" ", "_")
        district_value = current_option.get_attribute("value")

        if not district_value or district_value == "0":
            j += 1
            continue

        print(f"📍 Processing {state_name} → {district_name}")

        # Select district
        driver.execute_script(
            "arguments[0].value = arguments[1]; arguments[0].dispatchEvent(new Event('change'));",
            district_dropdown,
            district_value
        )
        time.sleep(2)

        # Click search
        search_button = driver.find_element(By.XPATH, "//input[@type='submit' and @value='Search']")
        driver.execute_script("arguments[0].click();", search_button)

        # Wait for results
        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.ID, "myTable"))
            )
        except:
            print(f"⚠ No results for {state_name} → {district_name}")
            j += 1
            # Reload page and re-select state for next district
            loadpage()
            states_dropdown = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.ID, "State"))
            )
            driver.execute_script(
                "arguments[0].value = arguments[1]; arguments[0].dispatchEvent(new Event('change'));",
                states_dropdown,
                state_value
            )
            time.sleep(2)
            continue

        # ✅ Change "Show entries" dropdown to 100
        try:
            show_entries = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.NAME, "myTable_length"))
            )
            Select(show_entries).select_by_value("100")
            time.sleep(3)
        except Exception as e:
            print("⚠ Could not change rows per page:", e)

        # Collect all school data from table (with pagination)
        district_data = []
        
        while True:
            # Extract data from current page
            page_data = extract_table_data()
            district_data.extend(page_data)
            
            # Check if there's a next page
            try:
                next_btn = driver.find_element(By.ID, "myTable_next")
                if "disabled" in next_btn.get_attribute("class"):
                    break
                driver.execute_script("arguments[0].click();", next_btn)
                time.sleep(3)
            except:
                break

        # Add data to global collection
        all_data.extend(district_data)

        # Save results for this district
        if district_data:
            df = pd.DataFrame(district_data).fillna("")
            df.drop_duplicates(inplace=True)
            filename = f"{state_name}_{district_name}.xlsx"
            df.to_excel(filename, index=False)
            print(f"✅ Saved {filename} ({len(district_data)} schools)")
        else:
            print(f"❌ No data to save for {state_name} → {district_name}")

        # Reload page + re-select state for next district
        loadpage()
        states_dropdown = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.ID, "State"))
        )
        driver.execute_script(
            "arguments[0].value = arguments[1]; arguments[0].dispatchEvent(new Event('change'));",
            states_dropdown,
            state_value
        )
        time.sleep(2)

        j += 1

# Final save
save_master_file()
print("🎉 Scraping complete!")
driver.quit()
