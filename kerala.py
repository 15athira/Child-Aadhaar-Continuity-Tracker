import pandas as pd
import sys

print("▶ Starting Kerala Aadhaar analysis (policy-safe mode)...")

# -------------------------------
# 1. Load minimal columns
# -------------------------------
try:
    enrollment = pd.read_csv(
        "Enrollment.csv",
        usecols=["district", "age_0_5", "age_5_17"],
        low_memory=True
    )

    biometric = pd.read_csv(
        "Biometric.csv",
        usecols=["district", "bio_age_17_"],
        low_memory=True
    )

    demographic = pd.read_csv(
        "Demographic.csv",
        usecols=["district", "demo_age_17_"],
        low_memory=True
    )

except Exception as e:
    print("❌ CSV load failed:", e)
    sys.exit(1)

print("✔ CSVs loaded")

# -------------------------------
# 2. Normalize district names
# -------------------------------
def normalize_district(name):
    return name.strip().lower()

enrollment["district"] = enrollment["district"].apply(normalize_district)
biometric["district"] = biometric["district"].apply(normalize_district)
demographic["district"] = demographic["district"].apply(normalize_district)

print("✔ District names normalized")

# -------------------------------
# 3. Build district maps
# -------------------------------
enroll_map = {}
for _, r in enrollment.iterrows():
    enroll_map[r["district"]] = r["age_0_5"] + r["age_5_17"]

bio_map = {}
for _, r in biometric.iterrows():
    bio_map[r["district"]] = bio_map.get(r["district"], 0) + r["bio_age_17_"]

demo_map = {}
for _, r in demographic.iterrows():
    demo_map[r["district"]] = demo_map.get(r["district"], 0) + r["demo_age_17_"]

print("✔ District-wise aggregation complete")

# -------------------------------
# 4. Risk calculation (policy-safe)
# -------------------------------
results = []

for district, enrolled in enroll_map.items():
    updated_raw = bio_map.get(district, 0)

    # POLICY FIX: cap updates to enrolled
    updated = min(updated_raw, enrolled)

    if enrolled == 0:
        gap_pct = 0.0
    else:
        gap_pct = ((enrolled - updated) / enrolled) * 100

    if gap_pct > 70:
        risk = "High Risk"
    elif gap_pct > 40:
        risk = "Medium Risk"
    else:
        risk = "Low Risk"

    results.append((district.title(), enrolled, updated, round(gap_pct, 2), risk))

# -------------------------------
# 5. Output
# -------------------------------
print("\n📊 Kerala Child Aadhaar Continuity Report\n")
print("District | Enrolled | Effective Updates | Gap% | Risk")
print("-" * 65)

for r in sorted(results, key=lambda x: x[3], reverse=True):
    print(f"{r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]}")

print("\n✅ Completed successfully (policy-correct output).")
print("\n🧪 SIMULATION: Biometric Compliance Stress Test\n")

# Try different compliance scenarios
compliance_levels = [1.0, 0.8, 0.6, 0.4]

for factor in compliance_levels:
    print(f"\n--- Compliance Level: {int(factor*100)}% ---")
    print("District | Enrolled | Simulated Updates | Gap% | Risk")
    print("-" * 65)

    simulated_results = []

    for district, enrolled in enroll_map.items():
        actual_updates = min(bio_map.get(district, 0), enrolled)

        simulated_updates = int(actual_updates * factor)

        if enrolled == 0:
            gap_pct = 0.0
        else:
            gap_pct = ((enrolled - simulated_updates) / enrolled) * 100

        if gap_pct > 70:
            risk = "High Risk"
        elif gap_pct > 40:
            risk = "Medium Risk"
        else:
            risk = "Low Risk"

        simulated_results.append(
            (district.title(), enrolled, simulated_updates, round(gap_pct, 2), risk)
        )

    for r in sorted(simulated_results, key=lambda x: x[3], reverse=True):
        print(f"{r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]}")

import csv

# --------------------------------
# Export CURRENT (real) results
# --------------------------------
with open("kerala_current_status.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "District",
        "Children_Enrolled",
        "Effective_Biometric_Updates",
        "Gap_Percentage",
        "Risk_Level"
    ])

    for district, enrolled, updated, gap, risk in results:
        writer.writerow([district, enrolled, updated, gap, risk])

print("📁 Exported: kerala_current_status.csv")
# --------------------------------
# Export SIMULATION scenarios
# --------------------------------
simulation_levels = {
    80: 0.8,
    60: 0.6,
    40: 0.4
}

for label, factor in simulation_levels.items():
    filename = f"kerala_simulation_{label}.csv"

    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "District",
            "Children_Enrolled",
            "Simulated_Biometric_Updates",
            "Gap_Percentage",
            "Risk_Level"
        ])

        for district, enrolled, updated, gap, risk in results:
            simulated_updates = int(updated * factor)

            if enrolled == 0:
                gap_pct = 0.0
            else:
                gap_pct = ((enrolled - simulated_updates) / enrolled) * 100

            if gap_pct > 70:
                risk_sim = "High Risk"
            elif gap_pct > 40:
                risk_sim = "Medium Risk"
            else:
                risk_sim = "Low Risk"

            writer.writerow([
                district,
                enrolled,
                simulated_updates,
                round(gap_pct, 2),
                risk_sim
            ])

    print(f"📁 Exported: {filename}")

