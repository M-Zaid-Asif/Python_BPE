import pandas as pd
import requests
import io
import os

SHEET_ID = "1LuwfMy9BF8vAmpe0vbkrhcoasfgjjWnrZ3MH8xMS7zU"
GIDS = {
    "Fact_PIIAttribute": 0,
    "Dim_System": 1341476977,
    "Dim_LegalBasis": 820347432,
    "Dim_RetentionPolicy": 1626802591,
    "Dim_SensitivityLevel": 681051267,
    "Dim_ActionRule": 1860174551
}

BASE = f"https://docs.google.com/spreadsheets/d/1LuwfMy9BF8vAmpe0vbkrhcoasfgjjWnrZ3MH8xMS7zU/export?format=csv&gid="

LOCAL_FILE = "cached_dataset.pkl"
TS_FILE = "last_ts.txt"

dfs = {}

def load_sheets():
    dfs = {}
    for name, gid in GIDS.items():
        url = BASE + str(gid)
        df = pd.read_csv(io.StringIO(requests.get(url).text))
        dfs[name] = df
        print(f"✅ Loaded {name}")
    return dfs

def get_remote_ts():
    url = f"https://docs.google.com/spreadsheets/d/1LuwfMy9BF8vAmpe0vbkrhcoasfgjjWnrZ3MH8xMS7zU/edit"
    r = requests.get(url)
    return r.headers.get("last-modified", "")

def load_or_sync():
    remote_ts = get_remote_ts()

    # If no sheet change, use cached file
    if os.path.exists(TS_FILE):
        local_ts = open(TS_FILE).read().strip()
        if local_ts == remote_ts:
            print("✅ No change detected → loading cached dataset")
            df_cached = pd.read_pickle(LOCAL_FILE)

            print("\n✅ Cached dataset loaded")
            print("Shape:", df_cached.shape)
            print("Columns:", df_cached.columns.tolist())
            return df_cached

    print("🔄 Sheet updated → reloading data...")

    dfs = load_sheets()

    print("\n==== COLUMN LIST PER TABLE ====")
    for name, df in dfs.items():
        print(f"\n📌 {name} Columns:")
        print(df.columns.str.strip().tolist())

    # strip spaces from columns
    for key in dfs:
        dfs[key].columns = dfs[key].columns.str.strip()

    fact = dfs["Fact_PIIAttribute"].copy()

    df_analysis = (
        fact
        .merge(dfs["Dim_System"], on="SystemID", how="left")
        .merge(dfs["Dim_LegalBasis"], on="LegalBasisID", how="left")
        .merge(dfs["Dim_RetentionPolicy"], on="RetentionPolicyID", how="left")
        .merge(dfs["Dim_SensitivityLevel"], on="SensitivityLevelID", how="left")
        .merge(dfs["Dim_ActionRule"], on="ActionRuleID", how="left")
    )

    df_analysis.to_pickle(LOCAL_FILE)
    open(TS_FILE, "w").write(remote_ts)

    print("\n✅ Data merged & cached")
    print("Shape:", df_analysis.shape)
    print("Columns:", df_analysis.columns.tolist())
    return df_analysis


df_analysis = load_or_sync()
print("\n✅ Ready — df_analysis loaded")