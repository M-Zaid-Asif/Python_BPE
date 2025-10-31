from sync_script import load_or_sync

# Load dataset (auto-sync if needed)
df = load_or_sync()

# Inactive / Pending PII
# ---------------------------
pending = df[df["TaggingStatus"] == "Complete"]
cols = ["PIIAttributeID", "SystemName", "LevelName", "ActionType", "TaggingStatus"]

print("\nCompleted PII Items:", len(pending))
print(pending[cols])

high_risk = df[df["LevelName"] == "High"]

cols = ["PIIAttributeID", "SystemName", "LevelName", "ActionType", "TaggingStatus"]

print("\nHigh-Risk PII Count:", len(high_risk))
print(high_risk[cols])

system_counts = df.groupby("SystemName")["PIIAttributeID"].count()

print("\nPII Count per System:")
print(system_counts)

print("\n=== Detailed Records Per System ===")
for system in system_counts.index:
    subset = df[df["SystemName"] == system][["PIIAttributeID", "SystemName", "LevelName", "ActionType", "TaggingStatus"]]
    print(f"\n🔹 System: {system} — {len(subset)} records")
    print(subset)

high_volume_systems = system_counts[system_counts > 5].index.tolist()

print("\nSystems with > 5 PII attributes:")
print(high_volume_systems)

filtered = df[df["SystemName"].isin(high_volume_systems)]

cols = ["PIIAttributeID", "SystemName", "LevelName", "ActionType", "TaggingStatus"]

print("\nDetails of systems with >5 PII attributes:")
print(filtered[cols])


needs_encryption = df[df["EncryptionRequired"] == False]
cols = ["PIIAttributeID", "SystemName", "LevelName", "EncryptionRequired", "ActionType"]

print("\nEncryption Completed Count:", len(needs_encryption))
print(needs_encryption[cols])

group_check = df.groupby("SystemName")["EncryptionRequired"].all()

secure_systems = group_check[group_check == True].index.tolist()
print("\nSystems where all PII needs encryption:")
print(secure_systems)

print("\nDetails:")
print(df[df["SystemName"].isin(secure_systems)][["PIIAttributeID","SystemName","EncryptionRequired","LevelName"]])

print("\nCount by Automation Level:")
print(df["AutomationLevel"].value_counts())

subset = df[["PIIAttributeID", "SystemName", "AutomationLevel", "ActionType"]]
print("\nRecords by AutomationLevel:")
print(subset)

print("\nCount by Regulation:")
print(df["RegulationName"].value_counts())

for reg in df["RegulationName"].unique():
    subset = df[df["RegulationName"] == reg][["PIIAttributeID", "SystemName", "RegulationName", "LevelName"]]
    print(f"\nSample under: {reg}")
    print(subset)

print("\nCount by Sensitivity Level:")
print(df["LevelName"].value_counts())

for level in df["LevelName"].unique():
    subset = df[df["LevelName"] == level][["PIIAttributeID", "SystemName", "LevelName"]]
    print(f"\nSample from sensitivity: {level}")
    print(subset)

high_action = df[df["ActionType"].isin(["Delete", "Anonymize"])]
cols = ["PIIAttributeID", "SystemName", "LevelName", "ActionType", "TaggingStatus"]

print("\nDelete/Anonymize Actions:", len(high_action))
print(high_action[cols])

masking_needed = df[df["MaskingRequired"] == True]
cols = ["PIIAttributeID", "SystemName", "LevelName", "MaskingRequired", "ActionType"]

print("\nMasking Needed Count:", len(masking_needed))
print(masking_needed[cols])

print("\nAction vs Retention Duration Summary:")
print(df.groupby("ActionType")["RetentionPeriodDays"].describe())

strict_systems = df[df["RetentionPeriodDays"] <= 365]

cols = ["PIIAttributeID", "SystemName", "RetentionPeriodDays", "ActionType", "ReviewFrequency"]

print("\nSystems with strict retention (<=1 year):", len(strict_systems))
print(strict_systems[cols])

risky = df[(df["LevelName"]=="High") & (df["RetentionPeriodDays"] > 1095)]

cols = ["PIIAttributeID", "SystemName", "LevelName", "RetentionPeriodDays", "ActionType"]

print("\nHigh-sensitivity retained > 3 years:", len(risky))
print(risky[cols])

no_retention = df[df["RetentionPeriodDays"].isna()]

cols = [
    "PIIAttributeID", "SystemName", "LevelName",
    "RetentionPeriodDays", "ActionType", "TaggingStatus"
]

print("\nRecords without retention policy:", len(no_retention))
print(no_retention[cols])

print("\nReview Frequency Distribution:")
print(df["ReviewFrequency"].value_counts())

sample = df[["PIIAttributeID", "SystemName", "ReviewFrequency", "LevelName", "RetentionPeriodDays"]]
print("\nSample Records by Review Frequency:")
print(sample.head())

long_retention = df[df["RetentionPeriodDays"] >= 1825]  # >= 5 years

cols = [
    "PIIAttributeID", "SystemName", "RetentionPeriodDays",
    "LevelName", "ActionType", "AutomationLevel"
]

print("\nLong Retention Items (>= 5 years):", len(long_retention))
print(long_retention[cols])


cols = [
    "PIIAttributeID", "SystemName", "LevelName",
    "RegulationName", "ArticleReference", "LawfulPurpose",
    "RetentionPeriodDays", "ActionType", "TaggingStatus"
]

gdpr_map = df[df["RegulationName"] == "GDPR"][cols]

print("\nGDPR Mapped Data:")
print(gdpr_map)

for _, row in gdpr_map.iterrows():
    print(f"PII ID {row['PIIAttributeID']} from system '{row['SystemName']}' "
          f"is governed under GDPR {row['ArticleReference']} "
          f"for '{row['LawfulPurpose']}' and retained for "
          f"{row['RetentionPeriodDays']} days.")
