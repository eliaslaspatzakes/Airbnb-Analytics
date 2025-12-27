import streamlit as st
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

# ------------------------------------------------------------------
# PAGE CONFIGURATION
# ------------------------------------------------------------------
st.set_page_config(
    page_title="Airbnb Data Analysis",
    page_icon="🏠",
    layout="wide"
)

# ------------------------------------------------------------------
# DATA CLEANING FUNCTION
# ------------------------------------------------------------------
@st.cache_data
def load_and_clean_data(uploaded_file):
    # Load Data
    df = pd.read_csv(uploaded_file, low_memory=False)
    
    # 1. Drop unnecessary columns
    cols_to_drop = ["license", "house_rules", "lat", "long"]
    existing_drop = [c for c in cols_to_drop if c in df.columns]
    df = df.drop(columns=existing_drop, axis=1)

    # 2. Drop rows with missing NAME
    df = df.dropna(subset=["NAME"])

    # 3. Clean Construction Year
    df["Construction year"] = df["Construction year"].astype("str")
    df["Construction year"] = df["Construction year"].str.replace(".0", "", regex=False)

    # 4. Fill Country & Code
    df.loc[:, "country"] = df["country"].fillna("United States   ")
    df.loc[:, "country code"] = df["country code"].fillna("US")

    # 5. Fill Host Identity
    df.loc[:, "host_identity_verified"] = df["host_identity_verified"].fillna("unknown")

    # 6. Clean Instant Bookable
    df.loc[:, "instant_bookable"] = df["instant_bookable"].fillna("unknown")
    df.loc[:, "instant_bookable"] = df["instant_bookable"].astype("str")
    df.loc[:, "instant_bookable"] = df["instant_bookable"].str.replace("True", "Y").replace("False", "N")

    # 7. Clean Numeric Data
    def clean_numeric_data(dframe):
        replacements = {',': '', '$': ''}
        for col in dframe.columns:
            if dframe[col].dtype == 'object':
                for old, new in replacements.items():
                    dframe[col] = dframe[col].astype(str).str.replace(old, new, regex=False)
        return dframe

    df = clean_numeric_data(df)

    # 8. Date Conversion
    if "last review" in df.columns:
        df.loc[:, "last_review"] = pd.to_datetime(df["last review"], errors='coerce')
        df = df.drop("last review", axis=1)

    # 9. Drop NaNs
    subset_cols = ["last_review", "minimum nights", "reviews per month", 
                   "number of reviews", "availability 365", "review rate number", 
                   "calculated host listings count"]
    subset_cols = [c for c in subset_cols if c in df.columns]
    df = df.dropna(subset=subset_cols)

    # 10. Type Conversion
    int_cols = ["minimum nights", "number of reviews", "availability 365", "calculated host listings count"]
    for c in int_cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors='coerce').astype("int64")
    
    float_cols = ["price", "service fee"]
    for c in float_cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors='coerce')

    # 11. Remove Duplicates
    if "id" in df.columns and "host id" in df.columns:
        df = df.drop_duplicates(subset=["id", "NAME", "host id"])
    else:
        df = df.drop_duplicates()
        
    df = df.rename(columns={"NAME": "name"})
    
    return df

# ------------------------------------------------------------------
# SIDEBAR & UPLOAD
# ------------------------------------------------------------------
st.sidebar.title("Configuration")
uploaded_file = st.sidebar.file_uploader("Upload Airbnb_Open_Data.csv", type=["csv"])

if uploaded_file is None:
    st.info("👋 Please upload the Airbnb dataset to begin the analysis.")
    st.stop()

with st.spinner('Cleaning data...'):
    df = load_and_clean_data(uploaded_file)

st.sidebar.success("Data Loaded!")
st.sidebar.metric("Total Listings", f"{len(df):,}")

# ------------------------------------------------------------------
# MAIN TABS
# ------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 Overview", 
    "💰 Pricing", 
    "📍 Neighbourhoods", 
    "🔥 Demand",
    "📈 Correlations",
    "💡 Smart Guide"
])

# ==================================================================
# TAB 1: OVERVIEW & SUPPLY
# ==================================================================
with tab1:
    st.subheader("Supply & Availability")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        # Pie Chart
        df_book = df[df["instant_bookable"] != "unknown"]
        df_book_counts = df_book["instant_bookable"].value_counts().reset_index()
        df_book_counts.columns = ["instant_bookable", "count"]
        
        fig, ax = plt.subplots(figsize=(4, 4))
        ax.pie(
            df_book_counts["count"],
            labels=df_book_counts["instant_bookable"],
            autopct='%1.1f%%',
            startangle=90,
            colors=['#66b3ff','#99ff99']
        )
        ax.set_title("Instant Bookable Ratio")
        st.pyplot(fig)
        
        majority_bookable = df_book_counts.iloc[0]['instant_bookable']
        st.info(f"**Insight:** The majority of listings ({df_book_counts.iloc[0]['count']:,}) are **{'Instant Bookable' if majority_bookable == 'Y' else 'Not Instant Bookable'}**.")

    with col2:
        availability_0 = (df["availability 365"] == 0).sum()
        availability_300 = (df["availability 365"] >= 300).sum()
        total_avail = availability_0 + availability_300
        
        if total_avail > 0:
            prob_0 = round(availability_0 / total_avail * 100, 1)
            prob_300 = round(availability_300 / total_avail * 100, 1)
        
        st.metric("Fully Booked (0 Days Avail)", f"{prob_0}%")
        st.metric("Long-Term Available (>300 Days)", f"{prob_300}%")
        
        st.markdown("""
        **Availability Insight:**
        * High percentage of fully booked homes indicates strong market demand.
        * Listings with >300 days availability might be inactive or overpriced.
        """)

# ==================================================================
# TAB 2: PRICING STRATEGY (UPDATED SIZING)
# ==================================================================
with tab2:
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("**Median Price Distribution**")
        df["median_price"] = df.groupby("room type")["price"].transform("median")
        df_room = df[["room type", "price"]].copy()
        
        fig, ax = plt.subplots(figsize=(7, 5))
        sns.boxplot(data=df_room, x="room type", y="price", ax=ax, palette="Set2")
        plt.xlabel("Room Type")
        sns.despine()
        st.pyplot(fig)
        
        most_expensive = df_room.groupby("room type")["price"].median().idxmax()
        st.info(f"**Insight:** **{most_expensive}** is the most expensive category. Private rooms offer a budget-friendly alternative with significantly lower variance.")

    with col_b:
        st.markdown("**Price by Construction Year**")
        df_con = df[df["Construction year"] != "nan"]
        g = df_con.groupby("Construction year")["price"].mean().reset_index()

        # UPDATED SIZE: (7, 5) for better width
        fig, ax = plt.subplots(figsize=(7, 5))
        sns.lineplot(data=g, x="Construction year", y="price", marker="o", ax=ax, color="#ff7f0e")
        plt.xticks(rotation=45)
        plt.ylabel("Avg Price ($)")
        sns.despine()
        st.pyplot(fig)
        
        st.info("**Insight:** Construction year has minimal impact on price. Older and newer homes are priced similarly, suggesting location matters more than age.")

# ==================================================================
# TAB 3: NEIGHBOURHOOD ANALYSIS
# ==================================================================
with tab3:
    col_c, col_d = st.columns(2)

    # 1. Top Neighbourhoods
    with col_c:
        st.markdown("**Top 10 Neighbourhoods (Rated)**")
        df_neigh = df.groupby("neighbourhood").agg({"price": "median", "review rate number": "median"}).reset_index()
        df_neigh = df_neigh.sort_values(by=["review rate number"], ascending=False).head(10)

        fig, ax = plt.subplots(figsize=(6, 4))
        ax.barh(df_neigh["neighbourhood"], df_neigh["price"], color=sns.color_palette("viridis", 10))
        ax.set_xlabel("Median Price ($)")
        sns.despine()
        st.pyplot(fig)
        
        top_n = df_neigh.iloc[0]['neighbourhood']
        top_p = df_neigh.iloc[0]['price']
        st.info(f"**Insight:** **{top_n}** is the highest-rated neighbourhood with a median price of **${top_p}**.")

    # 2. Overpriced Analysis
    with col_d:
        st.markdown("**Overpriced Listings Count**")
        
        df_n = df[["neighbourhood group", "price", "review rate number"]].copy()
        g = df_n.groupby("neighbourhood group")
        q75_p = g["price"].transform(lambda s: s.quantile(0.75))
        q25_r = g["review rate number"].transform(lambda s: s.quantile(0.25))
        
        df_n["Overpriced"] = np.where((df_n["price"] > q75_p) & (df_n["review rate number"] < q25_r), 1, 0)
        ov_counts = df_n.groupby("neighbourhood group")["Overpriced"].sum().reset_index().sort_values("Overpriced", ascending=False)
        
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.barplot(data=ov_counts, x="neighbourhood group", y="Overpriced", ax=ax, palette="magma")
        plt.xticks(rotation=45)
        sns.despine()
        st.pyplot(fig)
        
        worst_offender = ov_counts.iloc[0]['neighbourhood group']
        st.info(f"**Insight:** **{worst_offender}** has the highest number of 'Overpriced' listings (High Price + Low Rating).")

# ==================================================================
# TAB 4: DEMAND HOTSPOTS
# ==================================================================
with tab4:
    col_e, col_f = st.columns([2, 1])
    
    with col_e:
        st.markdown("**Hotspots vs Weak Demand**")
        
        df_av = df[["neighbourhood group", "price", "availability 365"]].copy()
        avail = df_av.groupby("neighbourhood group")
        
        q25_p = avail["price"].transform(lambda x: x.quantile(0.25))
        q75_p = avail["price"].transform(lambda x: x.quantile(0.75))
        q25_a = avail["availability 365"].transform(lambda x: x.quantile(0.25))
        q75_a = avail["availability 365"].transform(lambda x: x.quantile(0.75))
        
        conditions = [
            (df_av["price"] < q25_p) & (df_av["availability 365"] > q75_a),
            (df_av["price"] > q75_p) & (df_av["availability 365"] < q25_a)
        ]
        choices = ["Weak Demand", "Hotspot"]
        df_av["demand"] = np.select(conditions, choices, default="Normal")
        
        df_plot = df_av[df_av["demand"] != "Normal"].groupby(["neighbourhood group", "demand"]).size().unstack().fillna(0)
        
        fig, ax = plt.subplots(figsize=(8, 4))
        df_plot.plot(kind="bar", ax=ax, color=["#ff9999", "#66b3ff"])
        plt.xticks(rotation=0)
        plt.title("Count of Listings")
        sns.despine()
        st.pyplot(fig)

    with col_f:
        st.markdown("### 📝 Summary")
        hotspot_leader = df_plot["Hotspot"].idxmax()
        weak_leader = df_plot["Weak Demand"].idxmax()
        
        st.success(f"**🔥 Hotspot Leader: {hotspot_leader}**")
        st.markdown(f"Properties here are expensive but fully booked.")
        
        st.warning(f"**❄️ Weak Demand: {weak_leader}**")
        st.markdown(f"Properties here are cheap but sit empty.")

# ==================================================================
# TAB 5: CORRELATIONS
# ==================================================================
with tab5:
    col_g, col_h = st.columns([1, 1])
    
    with col_g:
        st.markdown("**Correlation Matrix**")
        num_cols = ["price", "availability 365", "number of reviews", "minimum nights", "service fee"]
        corr = df[num_cols].corr()
        
        fig, ax = plt.subplots(figsize=(5, 4))
        sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", ax=ax)
        st.pyplot(fig)
        
    with col_h:
        st.info("""
        **Key Findings:**
        1. **Price & Service Fee (1.00):** Perfect correlation.
        2. **Price & Reviews (~0.00):** No correlation.
        3. **Availability & Reviews:** Slight negative trend.
        """)

# ==================================================================
# TAB 6: RECOMMENDATION GUIDE (WITH ROOM TYPE FILTER)
# ==================================================================
with tab6:
    st.header("🎯 Smart Recommendation Guide")
    st.markdown("Customize your preferences to find the perfect neighborhood match.")

    # --- 1. User Inputs (Interactive Filters) ---
    col_input1, col_input2, col_input3 = st.columns(3)
    
    with col_input1:
        travel_style = st.selectbox(
            "Choose your Travel Persona:", 
            ["🎒 Solo Budget Traveler", "💎 Value Seeker", "🏰 Luxury & Comfort"]
        )
    
    with col_input2:
        # Dynamic budget slider
        min_p, max_p = int(df["price"].min()), int(df["price"].max())
        target_budget = st.slider(
            "Max Nightly Budget ($):", 
            min_value=0, 
            max_value=1000, 
            value=150 if travel_style == "🎒 Solo Budget Traveler" else 400,
            step=10
        )
        
    with col_input3:
        # LOGIC: Pre-select room types based on persona, but allow user changes
        default_rooms = ["Private room", "Shared room"] if "Budget" in travel_style else \
                        ["Entire home/apt"] if "Luxury" in travel_style else \
                        ["Entire home/apt", "Private room"]
        
        selected_rooms = st.multiselect(
            "Preferred Room Types:",
            options=df["room type"].unique(),
            default=default_rooms
        )

    # --- 2. Logic Engine ---
    
    # Aggregated Data
    rec_df = df.groupby(["neighbourhood group", "neighbourhood", "room type"]).agg({
        "price": "median",
        "review rate number": "mean",
        "availability 365": "mean",
        "name": "count"
    }).reset_index()

    # Filter 1: Reliability (Areas with >5 listings)
    rec_df = rec_df[rec_df["name"] > 5]
    
    # Filter 2: Budget
    rec_df = rec_df[rec_df["price"] <= target_budget]
    
    # Filter 3: Room Type (User Selection)
    if selected_rooms:
        rec_df = rec_df[rec_df["room type"].isin(selected_rooms)]
    else:
        st.warning("⚠️ Please select at least one Room Type.")
        st.stop()

    # --- 3. Persona Sorting Strategy ---
    
    top_picks = pd.DataFrame() 

    if travel_style == "🎒 Solo Budget Traveler":
        st.subheader("🤑 Top Wallet-Friendly Picks")
        st.caption("Strategy: Sorting strictly by Lowest Price first.")
        
        # Sort by Price (Low -> High) + Min Rating 3.0
        filtered = rec_df[rec_df["review rate number"] >= 3.0].sort_values("price", ascending=True)
        top_picks = filtered.head(5)

    elif travel_style == "💎 Value Seeker":
        st.subheader("🌟 Best Bang for Your Buck")
        st.caption("Strategy: Maximizing Quality per Dollar (Rating / Price).")
        
        # Sort by Value Score
        rec_df["value_score"] = rec_df["review rate number"] * (1000 / (rec_df["price"] + 1))
        filtered = rec_df.sort_values("value_score", ascending=False)
        top_picks = filtered.head(5)

    else: # Luxury
        st.subheader("👑 Premium & Popular Areas")
        st.caption("Strategy: The most expensive/exclusive areas that fit your budget & room choice.")
        
        # Sort by Price (High -> Low) + Min Rating 4.0
        filtered = rec_df[rec_df["review rate number"] >= 4.0].sort_values("price", ascending=False)
        top_picks = filtered.head(5)

    # --- 4. Display Results ---
    if not top_picks.empty:
        for index, row in top_picks.iterrows():
            with st.container():
                c1, c2, c3, c4 = st.columns([3, 2, 2, 2])
                
                with c1:
                    st.markdown(f"### 📍 {row['neighbourhood']}")
                    st.caption(f"{row['neighbourhood group']} • {row['room type']}")
                
                with c2:
                    st.metric("Median Price", f"${int(row['price'])}")
                
                with c3:
                    rating = row['review rate number']
                    color = "🟢" if rating >= 4.0 else "🟡" if rating >= 3.5 else "🔴"
                    st.metric("Avg Rating", f"{rating:.2f} {color}")
                
                with c4:
                    st.metric("Availability", f"{int(row['availability 365'])} days")
                
                st.markdown("---")
    else:
        st.error(f"🚫 No listings found. Try increasing your budget (Current: ${target_budget}) or adding more Room Types.")