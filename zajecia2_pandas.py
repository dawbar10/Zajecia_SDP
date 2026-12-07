import os
import numpy as np
import pandas as pd

# 1. Do czego służy DataFrame? Jak tworzyć takie obiekty?
data = {
    "name": ["Adam", "Beata", "Celina"],
    "age": [25, 31, 28],
    "city": ["Poznań", "Wrocław", "Gdańsk"],
}
df = pd.DataFrame(data)
print(df)
## DataFrame to dwuwymiarowa struktura danych w bibliotece Pandas przypominająca tabelę relacyjną lub arkusz kalkulacyjny z etykietowanymi kolumnami i wierszami
## Obiekt DataFrame można tworzyć m.in. ze słowników list, tablic NumPy, list słowników czy poprzez import z plików zewnętrznych (np. CSV, JSON, Excel)

# DataFrame tworzyć możemy też z numpy array:
array = np.array([
    [25, 180],
    [31, 172],
    [28, 185],
])
df_from_np = pd.DataFrame(
    array,
    columns=["age", "height"],
)
print(df_from_np)

# 2. W jaki sposób możemy odczytywać informacje o obiekcie DataFrame?
# Podstawowe informacje:
print(df.shape)  # Rozmiar
print(df.columns)  # Nazwy kolumn
print(df.dtypes)  # Typy danych
print(df.index)  # Indeksy

###
# Przy okazji: indeksy można też zmienić
df = df.set_index("name")
print(df.index)

# ...I przywrócić z powrotem na numeryczne
df = df.reset_index()

# Alternatywnie - resetując indeks ręcznie:
df["name"] = df.index
df = df.set_index(np.asarray([0, 1, 2]))
###

# Wyświetlenie początku danych:
print(df.head(1))

# Podsumowanie informacji o DataFrame:
print(df.info())

# 3. W jaki sposób możemy odczytywać dane z obiektu DataFrame?
# Odczytywanie wartości kolumny:
print(df["name"])  # Series
print(df[["name", "city"]])  # Nowa, mała ramka danych

# Odczytywanie wartości wiersza:
print(df.iloc[1])
print(df.loc[1])

# Różnicę między iloc i loc łatwo zauważyć:
df2 = df.set_index("name")
print(df2.iloc[1])
print(df2.loc["Beata"])
## iloc (integer-location) odwołuje się do fizycznej pozycji wiersza/kolumny za pomocą indeksu liczbowego (0, 1, ...)
## loc odwołuje się do jawnych etykiet indeksu (np. nazwy wiersza 'Beata' lub nazwy kolumny)

# Możemy też podawać zakres, np.:
print(df.iloc[0:2])

# Odczytywanie wartości konkretnej komórki:
print(df.loc[2, "name"])
print(df.iloc[2, 2])

# 4. W jaki sposób możemy filtrować dane za pomocą warunków?
# Tworzenie maski:
print(df["age"] > 25)

# Filtrowanie danych:
print(df[df["age"] > 25])  # Po jednej kolumnie
print(df[(df["age"] > 25) & (df["city"] == "Poznań")])

# 5. W jaki sposób możemy modyfikować dane w istniejącym obiekcie?
# Dodawanie nowej kolumny:
df["height"] = [191, 170, 155]  # Zewnętrzne dane
df["isAdult"] = df["age"] >= 18  # Na podstawie innych kolumn

# Edycja istniejącej kolumny:
df["age"] = df["age"] + 1

# Edycja konkretnej wartości:
df.loc[0, "name"] = "Artur"
print(df)

# 6. Jak zapisywać dane do pliku?
os.makedirs("temp", exist_ok=True)
path = os.path.join("temp", "data.csv")
df.to_csv(path)

# Możemy też wykorzystać parametryzację:
path2 = os.path.join("temp", "data2.csv")
df.to_csv(path2, index=False)  # Czym będzie różnić się ten zapis od poprzedniego?
## Zapis z parametrem index=False pomija zapisywanie kolumny z indeksami wierszy do pliku CSV, dzięki czemu plik zawiera wyłącznie kolumny z danymi

# %% Zadanie 7a
people_data = {
    "name": ["Anna", "Bartek", "Cezary", "Daria", "Emil", "Filip", "Grażyna", "Hubert", "Iga", "Jan"],
    "height_cm": [165, 180, 175, 160, 185, 190, 170, 178, 168, 182],
    "weight_kg": [58, 85, 74, 52, 90, 95, 63, 80, 55, 88],
}
df_people = pd.DataFrame(people_data)
df_people["bmi"] = df_people["weight_kg"] / ((df_people["height_cm"] / 100) ** 2)

print("--- Zadanie 7a ---")
print(df_people)

# %% Zadanie 7b
cities_data = {
    "city": ["Warszawa", "Kraków", "Poznań", "Wrocław"],
    "population": [1860000, 800000, 540000, 670000],
    "area_km2": [517.2, 327.0, 261.9, 292.8],
}
df_cities = pd.DataFrame(cities_data)
json_path = os.path.join("temp", "cities.json")

df_cities.to_json(json_path, orient="records", indent=4)
df_cities_read = pd.read_json(json_path)

print("--- Zadanie 7b ---")
print("Oryginał:\n", df_cities)
print("Wczytany:\n", df_cities_read)
print("Czy oba obiekty zawierają te same dane?:", df_cities.equals(df_cities_read))

# %% Zadanie 7c
df_people["age"] = [21, 35, 29, 42, 38, 24, 50, 45, 19, 31]
mean_age = df_people["age"].mean()

filtered_condition = (df_people["age"] > mean_age) & (df_people["bmi"] > 25)
result_7c = df_people.loc[filtered_condition, ["name", "age", "bmi"]]

print("--- Zadanie 7c ---")
print("Średnia wieku:", mean_age)
print("Osoby spełniające kryteria:\n", result_7c)
