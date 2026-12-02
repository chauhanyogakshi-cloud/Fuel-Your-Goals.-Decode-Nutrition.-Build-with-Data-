import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


# ==========================================================
# PAGE SETTINGS
# ==========================================================

st.set_page_config(
    page_title="SuperYou Protein Planner",
    page_icon="💪",
    layout="wide"
)


# ==========================================================
# PROJECT 1 FUNCTIONS
# ==========================================================

def get_multiplier(activity_level):

    if activity_level == "Sedentary":
        return 0.8

    elif activity_level == "Moderate":
        return 1.2

    elif activity_level == "Heavy Workout":
        return 1.6

    return 0.8


def calculate_protein(weight, multiplier):

    return weight * multiplier


def calculate_snack_target(daily_protein):

    return daily_protein * 0.30


def recommend_product_stack(snack_target):

    if snack_target <= 10:
        return "1x Classic Chocolate Wafer", 10

    elif snack_target <= 18:
        return (
            "1x Classic Chocolate Wafer + 1x Power Puffs",
            18
        )

    elif snack_target <= 27:
        return (
            "1x Mega Protein Wafer + 1x Classic Chocolate Wafer",
            30
        )

    else:
        return (
            "1x Fermented Yeast Protein Powder + "
            "1x Classic Chocolate Wafer",
            37
        )


# ==========================================================
# PROJECT 2: CREATE DATASET
# ==========================================================

def create_product_dataset():

    data = {
        "product_name": [
            "Classic Chocolate Wafer",
            "Coffee Protein Wafer",
            "Mega Protein Wafer",
            "Multigrain Protein Chips",
            "Power Puffs",
            "Fermented Yeast Protein Powder"
        ],

        "category": [
            "Wafer",
            "Wafer",
            "Wafer",
            "Chips",
            "Puffs",
            "Protein Powder"
        ],

        "protein_g": [
            10,
            12,
            20,
            10,
            8,
            27
        ],

        "calories": [
            190,
            187,
            281,
            167,
            145,
            123
        ],

        "fiber_g": [
            3,
            3,
            5,
            np.nan,
            np.nan,
            np.nan
        ],

        "serving_size_g": [
            40,
            40,
            60,
            40,
            33,
            36
        ]
    }

    return pd.DataFrame(data)


# ==========================================================
# PROJECT 2: CLEAN DATA
# ==========================================================

def clean_and_analyse_data(df):

    # Missing fiber values ko 0 se replace karna
    df["fiber_g"] = df["fiber_g"].fillna(0)

    # Protein per calorie
    df["protein_per_calorie"] = (
        df["protein_g"] / df["calories"]
    )

    # Protein per 100 calories
    df["protein_per_100_calories"] = (
        df["protein_g"] / df["calories"] * 100
    )

    # Protein per 100g product
    df["protein_per_100g"] = (
        df["protein_g"] / df["serving_size_g"] * 100
    )

    # Decimal values round karna
    df["protein_per_calorie"] = (
        df["protein_per_calorie"].round(3)
    )

    df["protein_per_100_calories"] = (
        df["protein_per_100_calories"].round(2)
    )

    df["protein_per_100g"] = (
        df["protein_per_100g"].round(2)
    )

    return df


# ==========================================================
# CREATE FINAL DATASET
# ==========================================================

df = create_product_dataset()
df = clean_and_analyse_data(df)


# ==========================================================
# APP TITLE
# ==========================================================

st.title("💪 SuperYou Protein Planner")

st.write(
    "Calculate your estimated daily protein target and "
    "explore SuperYou nutrition data."
)

st.info(
    "This is an educational project and not personalised "
    "medical or dietary advice."
)


# ==========================================================
# SIDEBAR INPUTS
# ==========================================================

st.sidebar.header("Your Details")


# NEW WEIGHT SLIDER
weight = st.sidebar.slider(
    "Select your body weight (kg)",
    min_value=20.0,
    max_value=200.0,
    value=60.0,
    step=0.5,
    format="%.1f kg"
)


activity_level = st.sidebar.selectbox(
    "Select your activity level",
    [
        "Sedentary",
        "Moderate",
        "Heavy Workout"
    ]
)


goal = st.sidebar.selectbox(
    "Select your goal",
    [
        "Maintain / General Fitness",
        "Muscle Gain"
    ]
)


# ==========================================================
# PROJECT 1 CALCULATIONS
# ==========================================================

multiplier = get_multiplier(activity_level)

# Muscle gain ke liye minimum multiplier 1.6
if goal == "Muscle Gain" and multiplier < 1.6:
    multiplier = 1.6


daily_protein_goal = calculate_protein(
    weight,
    multiplier
)

snack_target = calculate_snack_target(
    daily_protein_goal
)

recommendation, delivered_protein = (
    recommend_product_stack(snack_target)
)


# ==========================================================
# PROTEIN PLAN OUTPUT
# ==========================================================

st.header("Your Protein Plan")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Body Weight",
    f"{weight:.1f} kg"
)

col2.metric(
    "Protein Multiplier",
    f"{multiplier:.1f} g/kg"
)

col3.metric(
    "Daily Protein Goal",
    f"{daily_protein_goal:.1f} g"
)

col4.metric(
    "Snack Protein Target",
    f"{snack_target:.1f} g"
)

st.caption(
    "Snack target is 30% of the estimated daily protein goal."
)


# ==========================================================
# PRODUCT RECOMMENDATION
# ==========================================================

st.header("Recommended Demo Snack Stack")

st.success(
    f"Recommended stack: {recommendation}"
)

st.write(
    f"Protein delivered: **{delivered_protein}g**"
)

if delivered_protein >= snack_target:

    st.success(
        "This snack stack meets or exceeds your snack target."
    )

else:

    difference = snack_target - delivered_protein

    st.warning(
        f"This snack stack is {difference:.1f}g below "
        "your snack target."
    )


# ==========================================================
# MATCHING PRODUCTS
# ==========================================================

st.header("Products Matching Your Snack Target")

matching_products = df[
    df["protein_g"] >= snack_target
]

if not matching_products.empty:

    st.write(
        "These individual products meet or exceed your snack target:"
    )

    st.dataframe(
        matching_products[
            [
                "product_name",
                "category",
                "protein_g",
                "calories",
                "fiber_g"
            ]
        ],
        use_container_width=True
    )

else:

    st.warning(
        "No single product meets your snack target. "
        "Use the recommended stack or combine products."
    )

    highest_protein_product = df.loc[
        df["protein_g"].idxmax()
    ]

    st.write(
        f"Highest-protein product: "
        f"**{highest_protein_product['product_name']}** "
        f"with {highest_protein_product['protein_g']}g protein."
    )


# ==========================================================
# CLEANED DATASET
# ==========================================================

st.header("Cleaned Nutrition Dataset")

st.dataframe(
    df,
    use_container_width=True
)


# ==========================================================
# HIGH-PROTEIN PRODUCTS
# ==========================================================

st.header("High-Protein Products")

high_protein_products = df[
    df["protein_g"] >= 10
]

st.dataframe(
    high_protein_products[
        [
            "product_name",
            "category",
            "protein_g",
            "calories",
            "fiber_g",
            "protein_per_100_calories",
            "protein_per_100g"
        ]
    ],
    use_container_width=True
)


# ==========================================================
# BASIC INSIGHTS
# ==========================================================

st.header("Basic Product Insights")

highest_protein = df.loc[
    df["protein_g"].idxmax()
]

lowest_calorie = df.loc[
    df["calories"].idxmin()
]

best_efficiency = df.loc[
    df["protein_per_100_calories"].idxmax()
]

insight_col1, insight_col2, insight_col3 = st.columns(3)

insight_col1.info(
    f"Highest Protein\n\n"
    f"{highest_protein['product_name']}\n\n"
    f"{highest_protein['protein_g']}g protein"
)

insight_col2.info(
    f"Lowest Calories\n\n"
    f"{lowest_calorie['product_name']}\n\n"
    f"{lowest_calorie['calories']} calories"
)

insight_col3.info(
    f"Best Protein Efficiency\n\n"
    f"{best_efficiency['product_name']}\n\n"
    f"{best_efficiency['protein_per_100_calories']}g "
    "protein per 100 calories"
)


# ==========================================================
# MATPLOTLIB CHARTS
# ==========================================================

st.header("Product Charts")

chart_col1, chart_col2 = st.columns(2)


# Protein chart
with chart_col1:

    fig1, ax1 = plt.subplots(figsize=(8, 5))

    ax1.bar(
        df["product_name"],
        df["protein_g"],
        color="royalblue"
    )

    ax1.set_title("Protein Per Serving")
    ax1.set_xlabel("Product")
    ax1.set_ylabel("Protein (g)")

    plt.xticks(
        rotation=45,
        ha="right"
    )

    plt.tight_layout()

    st.pyplot(fig1)

    plt.close(fig1)


# Calories chart
with chart_col2:

    fig2, ax2 = plt.subplots(figsize=(8, 5))

    ax2.bar(
        df["product_name"],
        df["calories"],
        color="darkorange"
    )

    ax2.set_title("Calories Per Serving")
    ax2.set_xlabel("Product")
    ax2.set_ylabel("Calories")

    plt.xticks(
        rotation=45,
        ha="right"
    )

    plt.tight_layout()

    st.pyplot(fig2)

    plt.close(fig2)


# ==========================================================
# CSV DOWNLOAD
# ==========================================================

st.header("Download Cleaned Dataset")

csv_data = df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Cleaned Nutrition CSV",
    data=csv_data,
    file_name="superyou_nutrition_clean.csv",
    mime="text/csv"
)


# ==========================================================
# DISCLAIMER
# ==========================================================

st.divider()

st.caption(
    "Nutrition values in this project are demo values. "
    "Verify official product labels before using real product data. "
    "Consult a qualified professional for personalised nutrition advice."
)