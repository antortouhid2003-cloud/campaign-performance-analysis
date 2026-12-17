# Marketing Campaign Performance Analysis (SAMPLE / SYNTHETIC DATA)
import random, sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Step 1: make sample data (not from any real business)
random.seed(42)
types = {"Video": 0.030, "Image": 0.018, "Carousel": 0.023}  # assumed click rates
rows = []
for i in range(1, 121):
    t = random.choice(list(types))
    reach = random.randint(1000, 8000)
    clicks = int(reach * types[t] * random.uniform(0.7, 1.3))
    rows.append((i, f"2026-{random.randint(1,6):02d}", t, reach, clicks,
                 int(clicks * random.uniform(0.05, 0.20)), random.randint(500, 3000)))
df = pd.DataFrame(rows, columns=["id","month","content_type","reach","clicks","leads","cost_bdt"])
df.to_csv("campaigns.csv", index=False)

# Step 2: load into a database
db = sqlite3.connect(":memory:")
df.to_sql("campaigns", db, index=False)

# Step 3: ask questions with SQL
by_type = pd.read_sql("""
    SELECT content_type,
           COUNT(*) AS posts,
           ROUND(100.0 * SUM(clicks) / SUM(reach), 2) AS ctr_percent,
           ROUND(1.0 * SUM(cost_bdt) / SUM(leads), 1) AS cost_per_lead
    FROM campaigns GROUP BY content_type ORDER BY ctr_percent DESC
""", db)
by_month = pd.read_sql("SELECT month, SUM(leads) AS leads FROM campaigns GROUP BY month ORDER BY month", db)
print(by_type, by_month, sep="\n\n")

cost_month = pd.read_sql(
    "SELECT month, SUM(cost_bdt) AS total_cost FROM campaigns GROUP BY month ORDER BY month", db)
print(cost_month)

# Step 4: charts
fig, ax = plt.subplots(1, 3, figsize=(13, 4))
ax[0].bar(by_type.content_type, by_type.ctr_percent); ax[0].set_title("Click-through rate (%)")
ax[1].bar(by_type.content_type, by_type.cost_per_lead); ax[1].set_title("Cost per lead (BDT)")
ax[2].plot(by_month.month, by_month.leads, marker="o"); ax[2].set_title("Leads by month")
ax[2].tick_params(axis="x", rotation=45)
fig.suptitle("Campaign Performance (sample data)")
plt.tight_layout(); plt.savefig("dashboard.png", dpi=150)
