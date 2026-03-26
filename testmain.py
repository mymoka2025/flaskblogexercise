import requests
import pandas as pd

url = "https://api.worldbank.org/v2/country/all/indicator/SP.DYN.LE00.IN?format=json&per_page=20000"

response = requests.get(url)
response.raise_for_status()

data = response.json()

records = data[1]

rows = []
for item in records:
    rows.append({
        "country": item["country"]["value"],
        "iso3": item["countryiso3code"],
        "year": int(item["date"]) if item["date"] else None,
        "lifeExp": item["value"]
    })

df = pd.DataFrame(rows)

df = df.dropna(subset=["lifeExp", "year"])
df = df[df["iso3"] != ""]

africa_countries = [
    "Algeria", "Angola", "Benin", "Botswana", "Burkina Faso",
    "Burundi", "Cameroon", "Cape Verde", "Central African Republic",
    "Chad", "Comoros", "Congo, Dem. Rep.", "Congo, Rep.",
    "Cote d'Ivoire", "Djibouti", "Egypt", "Equatorial Guinea",
    "Eritrea", "Eswatini", "Ethiopia", "Gabon", "Gambia",
    "Ghana", "Guinea", "Guinea-Bissau", "Kenya", "Lesotho",
    "Liberia", "Libya", "Madagascar", "Malawi", "Mali",
    "Mauritania", "Mauritius", "Morocco", "Mozambique",
    "Namibia", "Niger", "Nigeria", "Rwanda", "Sao Tome and Principe",
    "Senegal", "Seychelles", "Sierra Leone", "Somalia",
    "South Africa", "South Sudan", "Sudan", "Tanzania",
    "Togo", "Tunisia", "Uganda", "Zambia", "Zimbabwe"
]

df_africa = df[df["country"].isin(africa_countries)]
df_africa = df_africa.dropna(subset=["lifeExp"])

df_africa_avg = (
    df_africa.groupby("year")["lifeExp"]
    .mean()
    .reset_index()
    .sort_values("year")
)

print(df_africa["country"].nunique())
print(df_africa_avg.head())
print(df_africa_avg.tail())
print(df_africa_avg.shape)
"""------------------"""
asia_countries = [
    "Afghanistan", "Armenia", "Azerbaijan", "Bahrain", "Bangladesh",
    "Bhutan", "Brunei Darussalam", "Cambodia", "China", "Cyprus",
    "Georgia", "India", "Indonesia", "Iran, Islamic Rep.", "Iraq",
    "Israel", "Japan", "Jordan", "Kazakhstan", "Korea, Dem. People’s Rep.",
    "Korea, Rep.", "Kuwait", "Kyrgyz Republic", "Lao PDR", "Lebanon",
    "Malaysia", "Maldives", "Mongolia", "Myanmar", "Nepal", "Oman",
    "Pakistan", "Philippines", "Qatar", "Saudi Arabia", "Singapore",
    "Sri Lanka", "Syrian Arab Republic", "Tajikistan", "Thailand",
    "Timor-Leste", "Turkiye", "Turkmenistan", "United Arab Emirates",
    "Uzbekistan", "Viet Nam", "West Bank and Gaza", "Yemen, Rep."
]

df_asia = df[df["country"].isin(asia_countries)]
df_asia = df_asia.dropna(subset=["lifeExp"])

df_asia_avg = (
    df_asia.groupby("year")["lifeExp"]
    .mean()
    .reset_index()
    .sort_values("year")
)

print(df_asia["country"].nunique())
print(df_asia_avg.head())
print(df_asia_avg.tail())
print(df_asia_avg.shape)
"""------------------"""


"""------------------"""


"""------------------"""


"""------------------"""


"""------------------"""





print(df.head())
print(df.shape)
print(df.columns)

print(type(data))
print(len(data))
print(data[1][0])

