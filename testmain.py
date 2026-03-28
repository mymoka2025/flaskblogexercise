import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

def load_homeless_data():
    file_path = "static/files/2007-2024-PIT-Counts-by-State.xlsb"
    data = pd.read_excel(file_path, sheet_name=None, engine="pyxlsb")

    df_list = []

    for year, sheet in data.items():
        if year.isdigit():
            sheet.columns = sheet.columns.str.strip()

            temp = sheet[[
                "State",
                "Overall Homeless",
                "Sheltered Total Homeless Individuals"
            ]].copy()

            temp = temp.rename(columns={
                "Sheltered Total Homeless Individuals": "Sheltered Total"
            })

            temp["Year"] = int(year)
            df_list.append(temp)

    df_all = pd.concat(df_list, ignore_index=True)
    df_all = df_all[df_all["State"] != "Total"]

    df_all["Overall Homeless"] = pd.to_numeric(df_all["Overall Homeless"], errors="coerce")
    df_all["Sheltered Total"] = pd.to_numeric(df_all["Sheltered Total"], errors="coerce")

    df_all = df_all.dropna().reset_index(drop=True)

    df_all["Overall Homeless"] = df_all["Overall Homeless"].astype("int64")
    df_all["Sheltered Total"] = df_all["Sheltered Total"].astype("int64")

    return df_all


data = load_homeless_data()

plt.figure(figsize=(10, 6))

# 1. Plot ALL states in gray
for state in data["State"].unique():
    df_state = data[data["State"] == state]

    plt.plot(
        df_state["Year"],
        df_state["Overall Homeless"],
        color="gray",
        alpha=0.5,
        linewidth=1
    )

# 2. Find top 10 states from latest year
latest_year = data["Year"].max()

top_states = (
    data[data["Year"] == latest_year]
    .nlargest(10, "Overall Homeless")["State"]
    .tolist()
)

# 3. Plot highlighted states again in orange → red
colors = ["#b22222", "#d94841", "#e76f51", "#f28e2b", "#f4a261"]

for state, color in zip(top_states, colors):
    df_state = data[data["State"] == state]

    plt.plot(
        df_state["Year"],
        df_state["Overall Homeless"],
        color=color,
        linewidth=1
    )

plt.title("Homelessness by State Over Time")
plt.xlabel("Year")
plt.ylabel("Overall Homeless")
plt.show()