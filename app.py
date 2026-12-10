# MGIS 355 Project 2: Tokyo condo pricing app
# Loads the model trained in model.ipynb. The app never trains anything.

import json

import altair as alt
import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Tokyo condo starting price", layout="centered")


# 1. Load the model, what the app needs to know about it, and the 2025 test results, once per session
@st.cache_resource
def load_model():
    return joblib.load("model.joblib")


@st.cache_data
def load_info():
    with open("model_info.json", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def load_test():
    return pd.read_csv("data/test_results.csv")


model = load_model()
info = load_info()
test = load_test()
scores = info["scores_2025"]
forest_mae = (test["price_m"] - test["pred"]).abs().mean()
rule_mae = (test["price_m"] - test["rule_of_thumb"]).abs().mean()


def typical_miss(price):
    """MAE on 2025 test sales whose predicted price fell in the same band as this prediction."""
    edges = info["band_edges"]
    i = sum(price >= e for e in edges) - 1
    return info["band_labels"][i], info["band_mae"][i]


# 2. First screen: who this is for and what decision it supports
st.title("Tokyo condo starting price")
st.write("For real estate agents in Tokyo's 23 wards: a starting asking price for one pre-owned condo, "
         "set before any offer arrives.")
st.caption(f"Random forest trained on {info['train_rows']:,} real MLIT sales, 2019 to 2025. "
           f"Data: MLIT Real Estate Information Library, sales through {info['latest_quarter']}.")

tab_price, tab_good, tab_limits = st.tabs(["Price a unit", "How good is this?", "When not to trust it"])

# 3. Prediction view: inputs limited to values the model saw in training
with tab_price:
    opt = info["options"]
    c1, c2 = st.columns(2)
    with c1:
        ward = st.selectbox("Ward", opt["ward"], index=opt["ward"].index("Setagaya"))
        layout = st.selectbox("Layout", opt["layout"], index=opt["layout"].index("2LDK"))
        area = st.slider("Floor area (m²)", *info["area_range"], value=55, step=5)
        build_year = st.slider("Year built", *info["build_year_range"], value=2005)
        walk = st.slider("Walk to nearest station (minutes)", *info["walk_range"], value=8)
    with c2:
        structure = st.selectbox("Structure", opt["structure"], index=opt["structure"].index("RC"))
        renovated = st.selectbox("Renovated", opt["renovated"], index=opt["renovated"].index("No"))
        zoning = st.selectbox("Zoning", opt["zoning"], index=opt["zoning"].index("Mid/high-rise residential 1"))
        coverage = st.selectbox("Building coverage ratio (%)", info["coverage_values"],
                                index=info["coverage_values"].index(60), format_func=lambda v: f"{v:.0f}")
        far = st.selectbox("Floor area ratio (%)", info["far_values"], index=info["far_values"].index(200), format_func=lambda v: f"{v:.0f}")

    # 4. Build one row exactly like a training row; the sale quarter is the latest one in the data
    sale_year = int(info["latest_quarter"][:4])
    row = pd.DataFrame([{"area_m2": float(area), "walk_min": float(walk), "age": max(sale_year - build_year, 0),
                         "coverage_pct": float(coverage), "far_pct": float(far), "t": info["latest_t"],
                         "ward": ward, "layout": layout, "structure": structure, "zoning": zoning,
                         "renovated": renovated}])[info["num"] + info["cat"]]
    price = float(model.predict(row)[0])
    band, miss = typical_miss(price)
    rule = info["ward_ppm_2025"][ward] * area
    low, high = max(price - miss, 0), price + miss

    # 5. The prediction in terms the agent acts on
    m1, m2, m3 = st.columns(3)
    m1.metric("Suggested starting price", f"¥{price:,.1f}M")
    m2.metric("Typical miss", f"± ¥{miss:,.1f}M")
    m3.metric("Ward rule of thumb", f"¥{rule:,.1f}M")

    direction = "above" if price >= rule else "below"
    st.write(f"**Action:** start the listing near **¥{price:,.0f}M**. On 2025 sales the model's typical miss "
             f"for units predicted at {band} was ¥{miss:,.1f}M, so treat **¥{low:,.0f}M to ¥{high:,.0f}M** as the "
             f"range to check against two or three recent sales in the same building before you set the final price.")

    # 6. The sentence: computed from the inputs and the data, so it changes as the inputs change
    st.info(f"For a {area} m² {layout} in {ward} built in {build_year} ({sale_year - build_year} years old), "
            f"{walk} minutes from a station, the model suggests ¥{price:,.1f}M. That is "
            f"{abs(price / rule - 1):.0%} {direction} the ward rule of thumb "
            f"(¥{info['ward_ppm_2025'][ward]:.2f}M per m² from 2025 {ward} sales × {area} m² = ¥{rule:,.1f}M).")

# 7. How good is this: model against baselines on the 2025 test set, in yen
with tab_good:
    st.subheader("Tested on every 2025 sale the model never saw")
    st.write(f"The model was trained on 2019 to 2024 sales and tested on all {info['test_rows']:,} sales from 2025. "
             "The app uses the same recipe refit through 2025.")
    a, b = st.columns(2)
    a.metric("Model MAE (average miss)", f"¥{forest_mae:,.1f}M",
             delta=f"¥{forest_mae - rule_mae:,.1f}M vs rule of thumb", delta_color="inverse")
    b.metric("Rule of thumb MAE", f"¥{rule_mae:,.1f}M")

    table = pd.DataFrame(scores).T.loc[["baseline: mean price", "baseline: rule of thumb",
                                        "linear regression", "random forest"]]
    table["within ±10%"] = (table["within ±10%"] * 100).round(1).astype(str) + "%"
    st.dataframe(table.round(1), use_container_width=True)
    st.caption("RMSE is the headline because one large miss can lose a client. "
               "Mean error above zero means the model priced too low on average.")

    # 8. Slider: how close is close enough? Share of 2025 sales within the chosen tolerance
    tol = st.slider("How close counts as right? (± % of the sale price)", 5, 30, 10, step=5)
    model_hit = ((test["pred"] - test["price_m"]).abs() / test["price_m"] <= tol / 100).mean()
    rule_hit = ((test["rule_of_thumb"] - test["price_m"]).abs() / test["price_m"] <= tol / 100).mean()
    st.write(f"Within ±{tol}%: the model got **{model_hit:.0%}** of 2025 sales, the rule of thumb **{rule_hit:.0%}**.")
    if tol == 10:
        st.write("±10% is the line where a miss would change the asking price.")

    # 9. Where it misses most
    st.subheader("Where it misses most")
    by_ward = (test.assign(miss=(test["price_m"] - test["pred"]).abs())
               .groupby("ward")["miss"].mean().sort_values(ascending=False).round(1))
    #st.bar_chart(by_ward, x_label="Ward", y_label="Average miss (¥M)")
    chart = alt.Chart(by_ward.reset_index()).mark_bar().encode(
        x=alt.X("ward:N", sort="-y", title="Ward"),
        y=alt.Y("miss:Q", title="Average miss (¥M)"))
    st.altair_chart(chart, use_container_width=True)


# 10. Limits panel
with tab_limits:
    worst = by_ward.index[0]
    pct_miss = (test["price_m"] - test["pred"]).abs() / test["price_m"]
    big = test["pred"] >= 100
    under = (test["price_m"] - test["pred"]).mean()
    c26 = info["check_2026"]["app model"]
    st.subheader("When not to trust it")
    st.markdown(f"""
- **Expensive units.** For units the model prices at ¥100M or more, the typical miss is
  ¥{(test.loc[big, 'price_m'] - test.loc[big, 'pred']).abs().mean():,.1f}M, and it was off by more than 10% on
  {(pct_miss[big] > 0.1).mean():.0%} of them. The weakest ward is {worst}, with an average miss of ¥{by_ward.iloc[0]:,.1f}M.
- **A rising market.** Prices kept rising after training, so the model priced 2025 sales too low by
  ¥{under:,.1f}M on average. The refit app model was checked on 2026 Q1–Q2 sales and missed by
  ¥{c26['MAE (¥M)']:,.1f}M on average, pricing too low by ¥{c26['mean error (¥M)']:,.1f}M.
- **Location inside a ward.** The model knows the ward and the walk to the station, not the street or the building.
  Two units in the same ward can differ a lot.
- **Training range.** 23 wards only. Homes of {info['area_range'][0]}–{info['area_range'][1]} m², built
  {info['build_year_range'][0]}–{info['build_year_range'][1]}, up to {info['walk_range'][1]} minutes' walk. Not trained
  on auctions, related-party sales, offices or shops.
- **Do not use it** as the final asking price, as an appraisal for a loan, or for units outside these ranges.
""")
    st.caption("Data: real MLIT sale prices from its survey of buyers and sellers, not synthetic.")
