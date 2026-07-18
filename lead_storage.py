import pandas as pd
import os

LEADS_FILE = "leads.csv"


def save_lead(name, contact, service):
    new_row = pd.DataFrame([{
        "name": name,
        "contact": contact,
        "service_interest": service,
        "timestamp": pd.Timestamp.now()
    }])

    if os.path.exists(LEADS_FILE):
        new_row.to_csv(LEADS_FILE, mode="a", header=False, index=False)
    else:
        new_row.to_csv(LEADS_FILE, mode="w", header=True, index=False)