import pandas as pd
import streamlit as st

st.set_page_config(page_title="TradeSpend AI", layout="wide")

# 1. Load the 3-Sheet Data
@st.cache_data
def load_data():
    basket_impact = pd.read_excel("Basket_Affinity.xlsx", sheet_name="Basket Impact")
    retailer_pref = pd.read_excel("Basket_Affinity.xlsx", sheet_name="Retailer Preference")
    cross_purchase = pd.read_excel("Basket_Affinity.xlsx", sheet_name="Cross Purchase")
    return basket_impact, retailer_pref, cross_purchase

basket_impact, retailer_pref, cross_purchase = load_data()

# --- APP NAVIGATION ---
st.sidebar.title("📊 Enterprise Modules")
app_page = st.sidebar.radio("Select Application:", [
    "1. Trade ROI Optimizer", 
    "2. Basket Matchmaker"
])

st.sidebar.divider()

# --- GLOBAL FILTERS ---
st.sidebar.header("Filter Configuration")
categories = basket_impact['Parent Brand'].dropna().unique()
selected_category = st.sidebar.selectbox("1. Select Category:", categories)
category_brands = basket_impact[basket_impact['Parent Brand'] == selected_category]['Focus Product'].unique()
selected_brand = st.sidebar.selectbox("2. Select Focus Brand:", category_brands)

# ==========================================
# PAGE 1: TRADE ROI OPTIMIZER (Your previous app)
# ==========================================
if app_page == "1. Trade ROI Optimizer":
    st.title("🎯 TradeSpend AI: ROI Optimizer")
    st.markdown("Scaling cross-category Basket Affinity into actionable Trade Promotion ROI.")

    if selected_brand:
        brand_retailers = retailer_pref[(retailer_pref['Focus Product'] == selected_brand) & (retailer_pref['Comparison Product'] == selected_brand)]
        brand_basket = basket_impact[basket_impact['Focus Product'] == selected_brand]
        
        if not brand_retailers.empty and not brand_basket.empty:
            top_retailer = brand_retailers.sort_values(by='Index', ascending=False).iloc[0]
            worst_retailer = brand_retailers.sort_values(by='Index', ascending=True).iloc[0]
            basket_lift = brand_basket['Basket Size Together'].iloc[0] - brand_basket['Basket Size Focus Only'].iloc[0]
            est_dollar_lift = basket_lift * 3.00 
            
            col1, col2 = st.columns(2)
            with col1:
                st.info("💡 **Retail Budget Reallocation**")
                st.write(f"Stop flat-funding your promotions. **{selected_brand}** over-indexes massively at **{top_retailer['Store with this combination']}** (Affinity Index: {top_retailer['Index']:,.0f}).")
                st.success(f"**Action:** Shift 20% of your trade spend from {worst_retailer['Store with this combination']} to {top_retailer['Store with this combination']}.")
            
            with col2:
                st.warning("🛒 **Co-Merchandising Dollar Impact**")
                st.write(f"When **{selected_brand}** is in the basket, the total basket size increases by **{basket_lift:.1f} items**.")
                st.success(f"**Action:** Pitch {top_retailer['Store with this combination']} buyers on end-cap placement. Assuming a \$3 avg item value, {selected_brand} drives an estimated **\${est_dollar_lift:.2f} of incremental revenue** per basket.")

            st.subheader(f"Data Proof: Retailer Affinity Index for {selected_brand}")
            chart_data = brand_retailers.sort_values('Index', ascending=False).set_index('Store with this combination')['Index']
            st.bar_chart(data=chart_data)

# ==========================================
# PAGE 2: BASKET MATCHMAKER (The New App)
# ==========================================
elif app_page == "2. Basket Matchmaker":
    st.title("🤝 The Basket Matchmaker")
    st.markdown("Identify non-obvious, highly profitable companion products for joint retail media & end-cap displays.")
    
    if selected_brand:
        # Filter the Cross Purchase dataset for the selected brand
        brand_matches = cross_purchase[cross_purchase['Focus Product'] == selected_brand].sort_values(by="Affinity Index", ascending=False)
        
        if not brand_matches.empty:
            top_match = brand_matches.iloc[0]
            
            st.divider()
            st.subheader(f"Strategic Partnership Opportunity: {selected_brand} + {top_match['Companion Product']}")
            
            # Executive Insight
            st.info("💡 **Joint Marketing Strategy**")
            st.write(f"The data shows a massive cross-purchase affinity between **{selected_brand}** and **{top_match['Companion Product']}** (Affinity Index: {top_match['Affinity Index']}).")
            st.write(f"Because {top_match['Companion Product']} sits in the {top_match['Companion Category']} aisle, shoppers do not naturally see these items together.")
            st.success(f"**Action:** Partner with the {top_match['Companion Product']} Brand Team to co-fund a Retail Media campaign and build a joint physical end-cap display. This splits the trade spend cost in half while maximizing basket conversion.")
            
            # Visual Data Table
            st.subheader(f"Top 5 Affinity Matches for {selected_brand}")
            
            # Clean up the dataframe for display
            display_df = brand_matches[['Companion Product', 'Companion Category', 'Affinity Index', 'Co-Purchase %']].reset_index(drop=True)
            
            # Streamlit dataframe styling
            st.dataframe(
                display_df.style.background_gradient(subset=['Affinity Index'], cmap='Greens'),
                use_container_width=True
            )
        else:
            st.error("No cross-purchase data available for this product.")