# 📚 CBSE Schools Scraper  

A Python-based web scraper to extract **CBSE-affiliated school details** (state-wise and district-wise) from the official CBSE SARAS portal.  
The script uses **Selenium + BeautifulSoup + Pandas** to automate data collection and save results in Excel files.  

---

## 🚀 Features
- Scrapes **all states and districts** from the CBSE portal.  
- Collects detailed info for each school:  
  - Serial Number  
  - Affiliation Number  
  - State & District  
  - Status  
  - School Name  
  - Head/Principal Name  
  - Address  
  - Website  
- Handles pagination and collects all schools in a district.  
- Saves results to:
  - Individual district Excel files → `StateName_DistrictName.xlsx`  
  - A **Master Excel file** with all collected data → `CBSE_Schools_Master_TIMESTAMP.xlsx`  
- Automatically avoids duplicates.  

---

## 🛠️ Requirements
- Python **3.8+**
- Google Chrome Browser  

### Install Dependencies
```bash
pip install selenium webdriver-manager pandas beautifulsoup4 openpyxl
````

---

## ▶️ Usage

1. Clone the repository or copy the script.
2. Run the script:

   ```bash
   python cbse_scraper.py
   ```
3. The scraper will:

   * Load the [CBSE SARAS Affiliation Portal](https://saras.cbse.gov.in/saras/AffiliatedList/ListOfSchdirReport)
   * Loop through each state and district
   * Extract school details
   * Save results in Excel files

---

## 📂 Output

* **District-wise Excel Files** → Example:

  ```
  Uttar_Pradesh_Lucknow.xlsx
  Maharashtra_Pune.xlsx
  ```
* **Master File** → Example:

  ```
  CBSE_Schools_Master_1694356789.xlsx
  ```

---

## ⚠️ Notes

* The script may take **several hours** to run for all states/districts because of the large dataset.
* If interrupted, partial files will still be saved.
* The scraper relies on the current CBSE portal structure — if the website changes, adjustments may be required.

---

## 📌 Example Record

| S\_No | Affiliation\_No | State         | District | Status | School\_Name      | Head\_Principal\_Name | Address              | Website                                       |
| ----- | --------------- | ------------- | -------- | ------ | ----------------- | --------------------- | -------------------- | --------------------------------------------- |
| 1     | 1234567         | Uttar Pradesh | Lucknow  | Active | ABC Public School | Mr. Ramesh Sharma     | Gomti Nagar, Lucknow | [www.abcschool.com](http://www.abcschool.com) |

---

## 👨‍💻 Author

Developed by **Aryan Agrahari** ✨
Feel free to fork, contribute, or suggest improvements!
