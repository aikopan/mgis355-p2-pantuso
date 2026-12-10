# Data note

## Source
- **What:** MLIT Real Estate Information Library, real estate transaction price information. These are actual sale prices from the Ministry of Land, Infrastructure, Transport and Tourism's survey of buyers and sellers. MLIT publishes them quarterly.
- **How I got it:** Downloaded as a CSV from the library's download page. Filters: Tokyo, pre-owned condominiums, 2019 Q1 to 2026 Q2. The file is `data/Tokyo_20191_20262.csv`, encoded in Shift-JIS (cp932).
- **License / terms:** Japanese government open data, free to reuse under the Real Estate Information Library terms of use.
- **Personal data:** None. MLIT only gives the district, never an address, so individual sales can't easily be identified.
- **Real or synthetic:** Real. The target is an observed sale price, not a score someone computed.

## Size
- 125,160 rows and 21 columns in the file, from 2019 Q1 to 2026 Q2. All rows are pre-owned condos, and every row has the same price category.
- 107,795 rows are in the 23 wards.
- The checkpoint exclusions leave 105,504 rows: special-circumstance sales, and rows missing build year or floor area.
- The scope filters leave **103,529 rows** for modeling (notebook step 5).
- Under GitHub's 100 MB limit (23 MB), so the full file is included.

## Five problems the file hid, and what I did about each

| # | Problem | How many (23 wards) | What I did |
|---|---|---|---|
| 1 | **Build year stored as text** ("2012年"), and 8 rows say "戦前" (prewar) instead of a year | 106,016 text values; 8 prewar | Stripped "年" and converted to a number. Dropped the 8 prewar rows, because they have no year to compute age from. |
| 2 | **Station distance is sometimes a text range** ("30分～60分", "1H～1H30", "2H～") instead of minutes | 178 | Replaced each range with its midpoint (45, 75, 105, 120 minutes). The app only offers 0–30 minutes, where every value is a real number. |
| 3 | **Floor area is capped as text** ("2,000㎡以上"), and areas are rounded to 5 m² | 1 capped value | Kept units of 15–150 m² only. That drops the capped row and the very large units, which are mostly offices and whole floors. |
| 4 | **752 exact duplicate rows** | 752 | **Kept.** 71% of the rows in duplicate groups are 1K studios of 15–25 m². MLIT rounds area, gives only the year built, and gives only the quarter of sale. Investment buildings have many identical studios, and several can sell in the same quarter at the same rounded price. These are most likely different sales, not copies (the same reasoning as Lab 9's telco duplicates). |
| 5 | **Prices from ¥0.2M to ¥16,000M**, including impossible ones: ¥16,000M for a 160 m² 3LDK, ¥3,600M for a 90 m² 2DK | 38 rows outside ¥0.05M–¥10M per m² after the other filters | Dropped them as data errors. ¥10M per m² is about twice the most expensive condos in Tokyo. This filter uses the price, so it is applied the same way to the training and test years, and it removes only 38 of 103,948 rows. |

## Other filters (scope, not errors)
- **Special-circumstance sales** (取引の事情等 filled in: auctions, related-party sales, possible defects, other): 529 rows dropped, as in the checkpoint. Their prices don't reflect the market.
- **Offices and shops**  and **open-floor units** : dropped. The app is for homes.
- **Missing coverage ratio, floor area ratio or station distance:** 381 rows dropped, so no missing values reach the model.

## Columns not used as features
| Column | Why not |
|---|---|
| 今後の利用目的 (buyer's intended use) | Comes from the buyer after the sale. Not known when the price is set. |
| 取引の事情等 (special circumstances) | Used only as a filter. |
| 地区名 (district), 最寄駅：名称 (station name) | 835 and 462 values in the 23 wards. Location comes from the ward and walk minutes instead. |
| 種類, 価格情報区分, 都道府県名 | One value in the whole file. |
| 市区町村コード | Same information as the ward name. |
| Price per m² / per tsubo | Computed from the sale price, which would be leakage. These columns are not in this export, and I never build them as features. |
