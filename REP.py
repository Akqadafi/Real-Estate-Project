# ---- 0. Imports ----
import os
import pandas as pd
import kaggle
import requests

# ---- 1. Setup Kaggle API ----
# Set Kaggle environment to find your key
os.environ['KAGGLE_CONFIG_DIR'] = r"C:\Users\Semio\.kaggle"

# ---- 2. Download HouseTS Dataset from Kaggle ----
print("Downloading HouseTS dataset...")
kaggle datasets download -d shengkunwang/housets-dataset --unzip -p "./housets_data"
house_df = pd.read_csv("./housets_data/HouseTS.csv")
print("HouseTS loaded:", house_df.shape)
print("Sample columns:", house_df.columns.tolist()[:10])

# ---- 3. Load ZIP ↔ PLACE Relationship File ----
print("Loading ZIP-to-PLACE mapping...")
zip_place_df = pd.read_csv("zcta_place_rel_10.csv", dtype=str)
zip_place_df = zip_place_df.rename(columns={
    "ZCTA5": "zipcode",
    "PLACEFP": "placefp",
    "PLACENAME": "Place Name",
    "STATE": "state"
})
zip_place_df = zip_place_df.dropna(subset=["Place Name"])
print("🗺️ ZIP-PLACE shape:", zip_place_df.shape)

# ---- 4. Fetch ACS 1-Year Profile Data for All U.S. Places ----
API_KEY = "YObdc66d2531b5923a650c12d7916cc089590dc7de"  # <-- Replace this!

acs_vars = {
    "DP03_0062E": "median_income",
    "DP03_0005E": "labor_force_pct",
    "DP02_0067PE": "hs_grad_pct",
    "DP02_0068PE": "bachelor_pct",
    "DP03_0096PE": "poverty_pct",
    "DP04_0089E": "median_gross_rent"
}
var_list = ",".join(acs_vars.keys())

# Query Census API for all places in the U.S.
print("🌐 Fetching ACS data from Census...")
acs_url = f"https://api.census.gov/data/2024/acs/acs1/profile?get=NAME,{var_list}&for=place:*&key={API_KEY}"
acs_resp = requests.get(acs_url)

# Parse and format
acs_data = pd.DataFrame(acs_resp.json()[1:], columns=acs_resp.json()[0])
acs_data = acs_data.rename(columns=acs_vars)
acs_data["Place Name"] = acs_data["NAME"].str.extract(r"^(.*), [A-Z]{2}$")[0]
acs_data["placefp"] = acs_data["place"]
print("Census data shape:", acs_data.shape)

# ---- 5. Merge ZIP ↔ PLACE with ACS Data ----
merged_mapping = zip_place_df.merge(acs_data, on="placefp", how="left")
print("Mapping ZIPs to Census data:", merged_mapping.shape)

# ---- 6. Merge Housing Data with Enriched Census Data ----
final_df = house_df.merge(merged_mapping, on="zipcode", how="left")
print("Final merged data:", final_df.shape)

# ---- 7. Output sample and save ----
print("Sample merged output:")
print(final_df[["zipcode", "Place Name", "median_income", "median_gross_rent"]].head())

# Save to disk
final_df.to_csv("enriched_housing_data.csv", index=False)
print("Saved to: enriched_housing_data.csv")
