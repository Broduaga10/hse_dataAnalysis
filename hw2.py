
import pandas as pd

df = pd.read_csv(
    "hw2/dirty_customers.csv",
    dtype="string",
    na_values=["-", "?", "none", "unknown"]
)

# 1. Удаление дубликатов
df = df.drop_duplicates()
df = df.drop_duplicates(subset="customer_id")

# 2. Исправление имён
names = df["full_name"].str.strip()
names = names.str.replace(r"\s+", " ", regex=True)
names = names.str.title()

unique_names = names.dropna().drop_duplicates()

pairs = pd.DataFrame({"full": unique_names})
pairs["short"] = pairs["full"].str[:-1]

mask = pairs["short"].isin(unique_names)
matches = pairs.loc[mask, ["short", "full"]]

name_fixes = matches.set_index("short")["full"].to_dict()
df["full_name"] = names.replace(name_fixes)

# 3. Очистка email
df["email"] = df["email"].str.strip().str.lower()

mask = df["email"].str.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", na=False)
df.loc[~mask, "email"] = pd.NA

# 4. Очистка возраста
df["age"] = pd.to_numeric(df["age"], errors="coerce")
df["age"] = df["age"].where(df["age"].between(0, 120))
df["age"] = df["age"].astype("Int64")

# 5. Очистка суммы заказа
df["order_amount"] = pd.to_numeric(df["order_amount"], errors="coerce")
df["order_amount"] = df["order_amount"].replace(1000000, pd.NA)
df["order_amount"] = df["order_amount"].where(df["order_amount"] >= 0)

# 6. Исправление статусов
df["account_status"] = df["account_status"].str.strip().str.title()

# 7. Исправление стран
df["country"] = df["country"].str.strip().str.lower()

df["country"] = df["country"].replace({
    "usa": "United States",
    "u.s.a.": "United States",
    "united states": "United States",
    "uk": "United Kingdom",
    "united kingdom": "United Kingdom"
})

# 8. Исправление дат
dates = df["signup_date"].str.strip()
df["signup_date"] = pd.to_datetime(dates, format="%d-%m-%Y", errors="coerce")

for fmt in ["%Y-%m-%d", "%B %d, %Y", "%m/%d/%Y"]:
    df["signup_date"] = df["signup_date"].fillna(
        pd.to_datetime(dates, format=fmt, errors="coerce")
    )

# 9. Очистка примечаний
df["notes"] = df["notes"].str.strip()
df["notes"] = df["notes"].str.replace("ReciÃ©ved", "Received", regex=False)

df["notes"] = df["notes"].replace([
    "lorem ipsum dolor sit amet",
    "test",
    "sample",
    "�� corrupted note �"
], pd.NA)

# 10. Удаление пустого столбца
df = df.drop(columns="unused_flag")

# 11. Удаление дубликатов по имени и email
mask = df["email"].notna() & df.duplicated(subset=["full_name", "email"])
df = df.loc[~mask]

# 12. Исправление типа ID и обновление индексов
df["customer_id"] = df["customer_id"].astype("Int64")
df = df.reset_index(drop=True)

print(df.shape)
print(df.head())
