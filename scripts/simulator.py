
import time, random
from datetime import datetime, timedelta
import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "shipments_live.csv")
WH_PATH = os.path.join(BASE_DIR, "data", "warehouses.csv")

products = [
    ("Laptop","Electronics"),
    ("Headphones","Accessories"),
    ("Smartphone","Electronics"),
    ("Keyboard","Accessories"),
    ("Tablet","Electronics"),
    ("Camera","Electronics"),
    ("Router","Networking"),
    ("Monitor","Electronics"),
    ("Power Bank","Accessories"),
    ("SSD","Components")
]
suppliers = ["TechWorld Pvt Ltd","SoundCo Pvt Ltd","GigaTrade India","MacroSupply LLP","NextGen Distributors"]

def step_update():
    df = pd.read_csv(DATA_PATH)
    # 1) Update statuses of some in-transit/delayed orders
    mod_ix = df[df["Status"].isin(["In Transit","Delayed"])].sample(frac=0.2, replace=False, random_state=None).index if len(df)>0 else []
    for ix in mod_ix:
        if random.random() < 0.7:
            # deliver (on-time or late)
            planned = pd.to_datetime(df.loc[ix, "Planned_Delivery"])
            # small jitter around planned time
            jitter_hours = random.randint(-6, 24)
            actual = planned + pd.Timedelta(hours=jitter_hours)
            df.loc[ix, "Actual_Delivery"] = actual.strftime("%Y-%m-%d %H:%M:%S")
            df.loc[ix, "Status"] = "Delivered" if actual <= planned + pd.Timedelta(hours=4) else "Delayed"
        else:
            # remain in transit
            df.loc[ix, "Status"] = "In Transit"

    # 2) Append a few new orders
    n_new = random.randint(2, 5)
    now = datetime.now()
    for _ in range(n_new):
        order_id = f"ORD-{df.shape[0] + random.randint(100,999)}"
        product, category = random.choice(products)
        supplier = random.choice(suppliers)
        wh = random.choice(pd.read_csv(WH_PATH)["warehouse"].tolist())
        order_dt = now
        lead_days = random.randint(2,6)
        planned_delivery = order_dt + timedelta(days=lead_days)
        status = random.choices(["In Transit","Pending"], weights=[0.9,0.1])[0]
        qty = random.randint(5,120)
        unit_cost = random.choice([800,1200,1500,2500,4000,8000,12000,25000,35000,45000])
        unit_price = int(unit_cost * random.uniform(1.05, 1.35))
        shipping_cost = random.choice([200,400,600,800,1200,1500,2000,2500])
        df.loc[df.shape[0]] = {
            "Order_ID": order_id,
            "Product": product,
            "Category": category,
            "Supplier": supplier,
            "Warehouse": wh,
            "Order_Timestamp": order_dt.strftime("%Y-%m-%d %H:%M:%S"),
            "Planned_Delivery": planned_delivery.strftime("%Y-%m-%d %H:%M:%S"),
            "Actual_Delivery": "",
            "Quantity": qty,
            "Unit_Cost": unit_cost,
            "Unit_Price": unit_price,
            "Shipping_Cost": shipping_cost,
            "Status": status
        }

    df.to_csv(DATA_PATH, index=False)

if __name__ == "__main__":
    print("Starting live simulator. Press Ctrl+C to stop.")
    while True:
        step_update()
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Updated live shipments.")
        time.sleep(5)  # update every 5 seconds
