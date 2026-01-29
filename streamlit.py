# ETF Analytics Dashboard - Main Streamlit App

import streamlit as st
import pandas as pd
from datetime import datetime
import time
import config
from api_client import fmp_client
from components import (
    display_etf_header,
    display_etf_description,
    plot_sector_allocation,
    plot_country_allocation,
    plot_country_allocation_map,
    display_holdings_table,
    plot_top_holdings_bar,
    create_summary_stats_grid,
    display_fund_disclosures,
    display_info_box,
    display_asset_exposure_table,
    display_fund_search_interface,
    display_historical_disclosure_selector,
    display_ai_chat_interface,
    plot_institutional_ownership_trends,
    display_market_summary_cards,
    display_top_movers_section,
    display_category_table,
    plot_volume_vs_performance_scatter,
    plot_top_bottom_performers,
    plot_market_heatmap,
    display_current_institutional_holders,
    plot_diversification_concentration_over_time,
    plot_sector_performance,
    plot_holdings_leaders_laggers,
    display_etf_info_dashboard,
    display_news_section,
    display_holdings_performance_table,
    plot_leading_etfs_performance
)
from utils import get_diversification_score, get_concentration_level

# Import AI Assistant if enabled
if config.ENABLE_AI_ASSISTANT:
    from ai_assistant import ai_assistant

# Import market data functions
from market_data import (
    get_all_etf_quotes_batch,
    get_top_movers,
    get_market_summary,
    filter_quotes_by_symbols
)

# Page Configuration
st.set_page_config(
    page_title=config.PAGE_TITLE,
    page_icon=config.PAGE_ICON,
    layout=config.LAYOUT,
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main {
        background-color: #0E1117;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        padding-left: 20px;
        padding-right: 20px;
        background-color: #1E1E1E;
        border-radius: 5px;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: #6C5CE7;
    }
    div[data-testid="stMetricValue"] {
        font-size: 28px;
        font-weight: 700;
    }
    .block-container {
        padding-top: 2rem;
    }
    </style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/000000/financial-growth-analysis.png", width=80)
    st.title("🔍 ETF Search")
    st.markdown("---")
    
    # ETF Symbol Input
    search_type = st.radio("Search Method", ["Quick Select", "Manual Entry"], horizontal=True)
    
    if search_type == "Quick Select":
        selected_etf = st.selectbox(
            "Select Popular ETF",
            config.POPULAR_ETFS,
            index=0
        )
    else:
        selected_etf = st.text_input(
            "Enter ETF Symbol",
            value="SPY",
            max_chars=10
        ).upper()
    
    st.markdown("---")
    
    # Search button
    search_button = st.button("🔍 Search ETF", type="primary", use_container_width=True)
    
    st.markdown("---")
    st.caption("💡 **Tip:** Use popular ETFs from the dropdown or enter any ETF symbol manually.")
    
    st.markdown("---")
    st.markdown("### 📊 About")
    st.caption("""
    This dashboard provides comprehensive analytics for ETFs including:
    - Key metrics and information
    - Holdings breakdown
    - Sector & country allocation
    - Fund disclosures
    """)
    
    if config.ENABLE_AI_ASSISTANT:
        st.markdown("---")
        st.markdown("### 🤖 AI Assistant")
        st.success("✅ AI Assistant Enabled")
        st.caption("""
        Ask questions about any ETF:
        - Get instant summaries
        - Risk analysis
        - Investment insights
        - Comparisons
        
        """)

# Main Content
st.title("📊 ETF Analytics Dashboard")

# Initialize session state
if 'current_etf' not in st.session_state:
    st.session_state.current_etf = "SPY"
if 'etf_data' not in st.session_state:
    st.session_state.etf_data = None

# Update current ETF if search button is clicked
if search_button:
    st.session_state.current_etf = selected_etf
    st.session_state.etf_data = None

# Fetch ETF data
@st.cache_data(ttl=3600)
def fetch_etf_data(symbol: str):
    """Fetch all ETF data with caching"""
    return {
        'info': fmp_client.get_etf_info(symbol),
        'holdings': fmp_client.get_etf_holdings(symbol),
        'sector_weights': fmp_client.get_etf_sector_weightings(symbol),
        'country_allocation': fmp_client.get_etf_country_allocation(symbol),
        'asset_exposure': fmp_client.get_etf_asset_exposure(symbol),
        'disclosures': fmp_client.get_fund_disclosure_holders_latest(symbol),
        'disclosure_dates': fmp_client.get_fund_disclosure_dates(symbol)
    }

# Load data
with st.spinner(f"Loading data for {st.session_state.current_etf}..."):
    etf_data = fetch_etf_data(st.session_state.current_etf)

# Check if data is available
if not etf_data['info'] or len(etf_data['info']) == 0:
    st.error(f"❌ No data found for ETF symbol: {st.session_state.current_etf}")
    st.info("💡 Please check the symbol and try again. Make sure it's a valid ETF ticker.")
    st.stop()

etf_info = etf_data['info'][0] if etf_data['info'] else None

# Display ETF Header
display_etf_header(etf_info)

st.markdown("---")

# Create Tabs for different sections
if config.ENABLE_AI_ASSISTANT:
    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
        "📈 Market Overview",
        "📋 Overview",
        "🏢 Holdings",
        "📊 Sector Analysis",
        "🌍 Geographic Allocation",
        "📄 Fund Disclosures",
        "🤖 AI Assistant",
    ])
else:
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📈 Market Overview",
        "📋 Overview",
        "🏢 Holdings",
        "📊 Sector Analysis",
        "🌍 Geographic Allocation",
        "📄 Fund Disclosures",
    ])

# TAB 1: Market Overview
with tab1:
    st.header("📈 ETF Market Overview")
    st.caption("Real-time market data and performance analysis")
    
    # Refresh button
    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
    
    st.markdown("---")
    
    # SECTION 1: Market Summary Cards
    with st.spinner("Loading market summary..."):
        all_quotes = get_all_etf_quotes_batch()
        
        if all_quotes:
            summary = get_market_summary(all_quotes)
            if summary:
                display_market_summary_cards(summary)
            else:
                st.error("Unable to generate market summary")
        else:
            st.error("Unable to fetch market data. Please try again later.")
            st.stop()
    
    st.markdown("---")
    
    # SECTION 2: Top Movers
    st.subheader("🎯 Today's Top Movers")
    
    gainers, losers = get_top_movers(all_quotes, n=5)
    display_top_movers_section(gainers, losers)
    
    st.markdown("---")
    
    # SECTION 3: Market Performance Visualizations
    st.subheader("📊 Market Performance Analysis")
    
    # Create sub-tabs for different visualizations
    viz_tab1, viz_tab2, viz_tab3, viz_tab4 = st.tabs([
        "📈 Volume vs Performance",
        "🏆 Top/Bottom Performers", 
        "🗺️ Market Heatmap",
        "⏱️ Intraday Performance"
    ])
    
    with viz_tab1:
        st.caption("Analyze the relationship between trading volume and daily performance")
        plot_volume_vs_performance_scatter(all_quotes)
        
        display_info_box(
            "💡 Understanding This Chart",
            "• **X-axis (log scale):** Trading volume - higher means more activity\n\n"
            "• **Y-axis:** Daily percentage change\n\n"
            "• **Color:** Green = positive, Red = negative\n\n"
            "• High volume + high change = significant market events",
            "📊"
        )
    
    with viz_tab2:
        st.caption("See the biggest winners and losers in today's market")
        
        col1, col2 = st.columns([4, 1])
        with col2:
            n_performers = st.selectbox("Show top/bottom:", [5, 10, 15, 20], index=0, key="n_performers")
        
        plot_top_bottom_performers(all_quotes, n=n_performers)
        
        display_info_box(
            "🎯 Market Sentiment",
            f"Showing top {n_performers} gainers (green) and losers (red). "
            "Large movements may indicate sector trends or company-specific news.",
            "📈"
        )
    
    with viz_tab3:
        st.caption("Visualize the entire market at a glance")
        plot_market_heatmap(all_quotes)
        
        display_info_box(
            "🗺️ Reading the Heatmap",
            "• **Size:** Represents relative magnitude of change\n\n"
            "• **Color:** Green (gains) to Red (losses)\n\n"
            "• **Hover:** See details for each ETF\n\n"
            "• Quickly identify market sectors and trends",
            "🔍"
        )
    
    with viz_tab4:
        st.caption("Track leading ETFs with customizable time intervals")
        
        # Get top 10 ETFs by volume or change for the chart
        top_etfs = sorted(all_quotes, key=lambda x: x.get('volume', 0), reverse=True)[:10]
        top_symbols = [etf['symbol'] for etf in top_etfs]
        
        plot_leading_etfs_performance(top_symbols)
        
        display_info_box(
            "⏱️ Intraday Analysis",
            "• **Intervals:** Choose from 1min to 4hour intervals\n\n"
            "• **Charts:** See real-time performance trends\n\n"
            "• **Comparison:** Compare multiple ETFs simultaneously\n\n"
            "• Use shorter intervals (1min, 5min) for day trading, longer intervals (1hour, 4hour) for swing trading",
            "📈"
        )
    
    st.markdown("---")
    
    # SECTION 4: ETF Category Dashboard
    st.subheader("🗂️ ETF Categories Dashboard")
    
    display_info_box(
        "📂 Category Explorer",
        "Browse ETFs by category. Click the 'Load' button next to any symbol to analyze that ETF in detail.",
        "🔍"
    )
    
    # Category selector tabs
    category_tabs = st.tabs(list(config.ETF_CATEGORIES.keys()))
    
    for idx, (category_name, subcategories) in enumerate(config.ETF_CATEGORIES.items()):
        with category_tabs[idx]:
            # Get all symbols for this category
            category_symbols = []
            for subcat_symbols in subcategories.values():
                category_symbols.extend(subcat_symbols)
            
            # Filter quotes for category
            category_quotes = filter_quotes_by_symbols(all_quotes, category_symbols)
            
            if category_quotes:
                # Display by subcategory
                for subcat_name, subcat_symbols in subcategories.items():
                    with st.expander(f"📂 {subcat_name}", expanded=True):
                        subcat_quotes = filter_quotes_by_symbols(category_quotes, subcat_symbols)
                        if subcat_quotes:
                            display_category_table(subcat_quotes, f"{category_name}_{subcat_name}")
                        else:
                            st.info(f"No data available for {subcat_name}")
            else:
                st.error(f"Unable to load data for {category_name}")
    
    st.markdown("---")
    
    # SECTION 5: Market News & Research
    st.subheader("📰 ETF Market News & Research")
    display_news_section(symbol=None, show_general=True)  # General market news only

# TAB 2: Overview
with tab2:
    st.header("Overview")
    
    # Description at the top
    display_etf_description(etf_info)
    
    st.markdown("---")
    
    # ETF Info Dashboard - Comprehensive Visual Overview
    display_etf_info_dashboard(etf_info)
    
    #st.markdown("---")
    
    # ETF-Specific News & Research
    display_news_section(symbol=st.session_state.current_etf, show_general=False)
    
    st.markdown("---")
    
    # Sector Breakdown (if available in info)
    if etf_info and 'sectorsList' in etf_info and etf_info['sectorsList']:
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("📊 Sector Composition")
            plot_sector_allocation(etf_info['sectorsList'], "Sector Breakdown")
        
        with col2:
            st.subheader("📈 Sector Details")
            sectors_df = pd.DataFrame(etf_info['sectorsList'])
            if not sectors_df.empty:
                sectors_df = sectors_df.sort_values('exposure', ascending=False)
                sectors_df['exposure'] = sectors_df['exposure'].apply(lambda x: f"{x:.2f}%")
                sectors_df = sectors_df.rename(columns={'industry': 'Sector', 'exposure': 'Exposure'})
                st.dataframe(sectors_df, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    
    # Additional Information
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("💼 Fund Details")
        info_data = {
            "ETF Company": etf_info.get('etfCompany', 'N/A'),
            "Asset Class": etf_info.get('assetClass', 'N/A'),
            "Domicile": etf_info.get('domicile', 'N/A'),
            "Inception Date": etf_info.get('inceptionDate', 'N/A'),
            "Holdings Count": etf_info.get('holdingsCount', 'N/A')
        }
        for key, value in info_data.items():
            st.write(f"**{key}:** {value}")
    
    with col2:
        st.subheader("💰 Financial Metrics")
        financial_data = {
            "NAV": f"${etf_info.get('nav', 0):.2f}",
            "NAV Currency": etf_info.get('navCurrency', 'N/A'),
            "Expense Ratio": f"{etf_info.get('expenseRatio', 0):.4f}%",
            "AUM": f"${etf_info.get('assetsUnderManagement', 0) / 1e9:.2f}B",
            "Avg Volume": f"{etf_info.get('avgVolume', 0):,.0f}"
        }
        for key, value in financial_data.items():
            st.write(f"**{key}:** {value}")


# TAB 3: Holdings
with tab3:
    st.header("🏢 Holdings Analysis")
    
    if etf_data['holdings'] and len(etf_data['holdings']) > 0:
        holdings = etf_data['holdings']
        
        # Summary Statistics
        st.subheader("📊 Portfolio Summary")
        create_summary_stats_grid(holdings)
        
        st.markdown("---")
        
        # Top Holdings Visualization
        col1, col2 = st.columns([3, 2])
        
        with col1:
            st.subheader("Top 10 Holdings")
            plot_top_holdings_bar(holdings, top_n=10)
        
        with col2:
            st.subheader("📈 Quick Stats")
            df_holdings = pd.DataFrame(holdings)
            
            total_market_value = df_holdings['marketValue'].sum()
            avg_weight = df_holdings['weightPercentage'].mean()
            max_weight = df_holdings['weightPercentage'].max()
            top_10_concentration = df_holdings.nlargest(10, 'weightPercentage')['weightPercentage'].sum()
            
            # Get diversification and concentration levels
            diversification = get_diversification_score(len(holdings))
            concentration_level = get_concentration_level(top_10_concentration)
            
            st.metric("Total Holdings", len(holdings))
            
            # Color-coded diversification
            if diversification == "High":
                st.success(f"**Diversification:** {diversification}")
            elif diversification == "Medium":
                st.warning(f"**Diversification:** {diversification}")
            else:
                st.error(f"**Diversification:** {diversification}")
            
            st.metric("Total Market Value", f"${total_market_value / 1e9:.2f}B" if total_market_value > 1e9 else f"${total_market_value / 1e6:.2f}M")
            st.metric("Average Weight", f"{avg_weight:.2f}%")
            st.metric("Max Single Weight", f"{max_weight:.2f}%")
            
            # Color-coded concentration
            if concentration_level == "Low":
                st.success(f"**Top 10 Concentration:** {concentration_level} ({top_10_concentration:.1f}%)")
            elif concentration_level == "Medium":
                st.warning(f"**Top 10 Concentration:** {concentration_level} ({top_10_concentration:.1f}%)")
            else:
                st.error(f"**Top 10 Concentration:** {concentration_level} ({top_10_concentration:.1f}%)")
        
        st.markdown("---")
        
        # Info box about diversification
        display_info_box(
            "Diversification Insight",
            f"With {len(holdings)} holdings, this ETF has \"{diversification}\" diversification. "
            f"The top 10 holdings represent {top_10_concentration:.1f}% of the portfolio, indicating {concentration_level.lower()} concentration. "
            f"{'High diversification helps reduce single-stock risk, though it also means individual stock performance has less impact on overall returns.' if diversification == 'High' else 'Consider the diversification level when assessing portfolio risk.'}",
            "🎯"
        )
        
        st.markdown("---")
        
        # Diversification & Concentration Over Time Analysis
        plot_diversification_concentration_over_time(st.session_state.current_etf)
        
        st.markdown("---")
        
        # Holdings Leaders & Laggers (showing which holdings drive ETF performance)
        plot_holdings_leaders_laggers(holdings, st.session_state.current_etf)
        
        st.markdown("---")
        
        # Asset Exposure Section
        if etf_data['asset_exposure'] and len(etf_data['asset_exposure']) > 0:
            with st.expander("🔍 Asset Exposure Analysis - Which ETFs hold similar assets?", expanded=False):
                st.caption("This shows other ETFs that hold the same underlying assets as this ETF")
                display_asset_exposure_table(etf_data['asset_exposure'], max_rows=15)
        
        st.markdown("---")
        
        # Detailed Holdings Table
        st.subheader("📋 Detailed Holdings")
        
        # Add filters
        col1, col2 = st.columns([1, 3])
        with col1:
            show_rows = st.selectbox("Rows to display", [10, 20, 50, 100], index=1)
        
        display_holdings_table(holdings, max_rows=show_rows)
        
        # Download button
        df_download = pd.DataFrame(holdings)
        csv = df_download.to_csv(index=False)
        st.download_button(
            label="📥 Download Holdings as CSV",
            data=csv,
            file_name=f"{st.session_state.current_etf}_holdings_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    else:
        st.info("No holdings data available for this ETF.")

# TAB 4: Sector Analysis
with tab4:
    st.header("📊 Sector Analysis")
    
    if etf_data['sector_weights'] and len(etf_data['sector_weights']) > 0:
        sector_weights = etf_data['sector_weights']
        
        # Sector Performance Chart (horizontal bar chart like market displays)
        st.subheader("📈 Sector Performance Overview")
        plot_sector_performance(sector_weights, st.session_state.current_etf)
        
        st.markdown("---")
        
        # Sector Analysis Insights (without pie chart)
        st.subheader("🔍 Sector Insights")
        
        df_sectors = pd.DataFrame(sector_weights)
        top_sector = df_sectors.loc[df_sectors['weightPercentage'].idxmax()]
        total_top_3 = df_sectors.nlargest(3, 'weightPercentage')['weightPercentage'].sum()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Top Sector", top_sector['sector'])
            st.caption(f"Weight: {top_sector['weightPercentage']:.2f}%")
        
        with col2:
            st.metric("Top 3 Concentration", f"{total_top_3:.2f}%")
            st.caption("Combined weight of top 3 sectors")
        
        with col3:
            st.metric("Number of Sectors", len(sector_weights))
            st.caption("Diversification across sectors")
        
        st.markdown("---")
        
        # Info box for sector analysis
        concentration_msg = "high" if total_top_3 > 50 else "moderate" if total_top_3 > 30 else "low"
        display_info_box(
            "Sector Concentration Analysis",
            f"The top sector ({top_sector['sector']}) represents {top_sector['weightPercentage']:.1f}% of holdings. "
            f"The top 3 sectors combined make up {total_top_3:.1f}% of the portfolio, indicating {concentration_msg} concentration. "
            f"{'This high concentration can increase sector-specific risk.' if total_top_3 > 50 else 'This provides targeted exposure while maintaining some diversification across sectors.'}",
            "💡"
        )
        
        st.markdown("---")
        
        # Holdings Performance Table - Shows which holdings are driving performance
        if etf_data['holdings'] and len(etf_data['holdings']) > 0:
            display_holdings_performance_table(etf_data['holdings'], st.session_state.current_etf)
        
    else:
        st.info("No sector weighting data available for this ETF.")

# TAB 5: Geographic Allocation
with tab5:
    st.header("🌍 Geographic Allocation")
    
    if etf_data['country_allocation'] and len(etf_data['country_allocation']) > 0:
        country_allocation = etf_data['country_allocation']
        
        # Add toggle for map vs bar chart
        view_option = st.radio(
            "View as:",
            ["🗺️ World Map", "📊 Bar Chart"],
            horizontal=True,
            key="country_view"
        )
        
        st.markdown("---")
        
        if view_option == "🗺️ World Map":
            plot_country_allocation_map(country_allocation, symbol=st.session_state.current_etf)
            
            display_info_box(
                "🗺️ Understanding the Map",
                "This map shows the geographic distribution of the ETF's assets. "
                "Darker colors indicate higher allocation percentages. "
                "Hover over countries to see exact percentages.",
                "💡"
            )
            
            st.markdown("---")
            
            # Show country breakdown table below map
            st.subheader("Country Breakdown")
            df_countries = pd.DataFrame(country_allocation)
            
            # Sort by weight
            if isinstance(df_countries['weightPercentage'].iloc[0], str):
                df_countries['weight_num'] = df_countries['weightPercentage'].str.rstrip('%').astype(float)
                df_countries = df_countries.sort_values('weight_num', ascending=False)
            
            display_df = df_countries[['country', 'weightPercentage']].copy()
            display_df = display_df.rename(columns={'country': 'Country', 'weightPercentage': 'Weight'})
            
            st.dataframe(display_df, use_container_width=True, hide_index=True)
        else:
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.subheader("Country Distribution")
                plot_country_allocation(country_allocation)
            
            with col2:
                st.subheader("Country Breakdown")
                df_countries = pd.DataFrame(country_allocation)
                
                # Sort by weight
                if isinstance(df_countries['weightPercentage'].iloc[0], str):
                    df_countries['weight_num'] = df_countries['weightPercentage'].str.rstrip('%').astype(float)
                    df_countries = df_countries.sort_values('weight_num', ascending=False)
                
                display_df = df_countries[['country', 'weightPercentage']].copy()
                display_df = display_df.rename(columns={'country': 'Country', 'weightPercentage': 'Weight'})
                
                st.dataframe(display_df, use_container_width=True, hide_index=True)
        
        st.markdown("---")
        
        # Geographic Insights
        st.subheader("🔍 Geographic Insights")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Top Country:**")
            top_country = df_countries.iloc[0]
            st.info(f"🌐 {top_country['country']} - {top_country['weightPercentage']}")
        
        with col2:
            st.write("**Diversification:**")
            num_countries = len(country_allocation)
            diversification = "High" if num_countries > 10 else "Medium" if num_countries > 5 else "Low"
            st.info(f"📊 {num_countries} countries - {diversification} diversification")
        
        st.markdown("---")
        
        # Info box for geographic allocation
        if 'weight_num' in df_countries.columns:
            top_country_weight = df_countries.iloc[0]['weight_num']
        else:
            top_country_weight = float(str(df_countries.iloc[0]['weightPercentage']).rstrip('%'))
        
        display_info_box(
            "Geographic Diversification",
            f"{top_country['country']} dominates with {top_country_weight:.1f}% allocation. "
            f"With {num_countries} {'country' if num_countries == 1 else 'countries'}, this ETF has {diversification.lower()} geographic diversification. "
            f"{'This concentrated geographic exposure can be beneficial for targeted regional strategies but may increase country-specific risk.' if num_countries <= 3 else 'Geographic diversification helps spread country-specific risks across multiple markets.'}",
            "🌍"
        )
        
    else:
        st.info("No country allocation data available for this ETF.")

# TAB 6: Fund Disclosures
with tab6:
    st.header("📄 Fund Disclosures")
    
    # Fund Search Section
    st.markdown("---")
    search_query = display_fund_search_interface()
    
    if search_query and len(search_query) > 2:
        with st.spinner(f"Searching for '{search_query}'..."):
            search_results = fmp_client.search_fund_by_name(search_query)
            
            if search_results and len(search_results) > 0:
                st.success(f"Found {len(search_results)} results")
                
                st.caption("💡 Click the 'Load' button next to any symbol to analyze that ETF")
                st.markdown("---")
                
                # Display interactive search results with Load buttons
                for idx, result in enumerate(search_results[:20]):  # Limit to 20 results
                    col1, col2, col3, col4, col5 = st.columns([1, 1.2, 2.5, 2, 1.5])
                    
                    with col1:
                        # Clickable Load button for each symbol
                        symbol = result.get('symbol', 'N/A')
                        if symbol != 'N/A' and symbol != 'NULL':  # Only create button for valid symbols
                            if st.button("📊 Load", key=f"load_etf_{symbol}_{idx}", type="secondary", use_container_width=True):
                                # Update session state to load new ETF
                                st.session_state.current_etf = symbol
                                st.session_state.etf_data = None
                                # Show success message
                                st.toast(f"✅ Loading {symbol}...", icon="🔄")
                                # Use a slight delay and then rerun
                                import time
                                time.sleep(0.5)
                                st.rerun()
                        else:
                            st.write("—")  # Dash for invalid symbols
                    
                    with col2:
                        st.markdown(f"**`{symbol}`**")
                    
                    with col3:
                        entity_name = result.get('entityName', 'N/A')
                        display_name = entity_name[:45] + "..." if len(entity_name) > 45 else entity_name
                        st.write(display_name)
                    
                    with col4:
                        series_name = result.get('seriesName', 'N/A')
                        display_series = series_name[:30] + "..." if len(series_name) > 30 else series_name
                        st.write(display_series)
                    
                    with col5:
                        class_name = result.get('className', 'N/A')
                        st.write(class_name)
                    
                    # Add a subtle divider between results
                    if idx < min(len(search_results), 20) - 1:
                        st.markdown("<hr style='margin: 5px 0; opacity: 0.2;'>", unsafe_allow_html=True)
                
                st.markdown("---")
                st.info("🎯 **Tip:** The selected ETF will load automatically and appear in the Overview tab with all details.")
            else:
                st.warning(f"No results found for '{search_query}'")
    
    st.markdown("---")
    
    if etf_data['disclosures'] and len(etf_data['disclosures']) > 0:
        disclosures = etf_data['disclosures']
        
        st.subheader("Latest Institutional Holders")
        st.caption("Mutual funds and institutions holding this ETF")
        
        # Summary metrics
        col1, col2, col3 = st.columns(3)
        
        df_disclosures = pd.DataFrame(disclosures)
        total_shares = df_disclosures['shares'].sum()
        num_holders = len(disclosures)
        avg_holding = df_disclosures['shares'].mean()
        
        with col1:
            st.metric("Total Institutional Holders", f"{num_holders:,}")
        
        with col2:
            st.metric("Total Shares Held", f"{total_shares:,.0f}")
        
        with col3:
            st.metric("Avg Shares per Holder", f"{avg_holding:,.0f}")
        
        st.markdown("---")
        
        # Display disclosures table
        col1, col2 = st.columns([1, 3])
        with col1:
            show_rows = st.selectbox("Rows to show", [10, 20, 50], index=1, key="disclosure_rows")
        
        display_fund_disclosures(disclosures, max_rows=show_rows)
        
        # Download button
        csv = df_disclosures.to_csv(index=False)
        st.download_button(
            label="📥 Download Disclosures as CSV",
            data=csv,
            file_name=f"{st.session_state.current_etf}_disclosures_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
        
        st.markdown("---")
        
        # Info box about institutional holders
        display_info_box(
            "Institutional Ownership Insight",
            f"{num_holders:,} institutional holders own this ETF. "
            f"High institutional ownership can indicate confidence from professional investors, though it may also lead to higher volatility during market shifts.",
            "💼"
        )
        
        st.markdown("---")
        
        # Historical Disclosure Section
        if etf_data['disclosure_dates'] and len(etf_data['disclosure_dates']) > 0:
            st.subheader("📅 Historical Disclosure Analysis")
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                # Display selector
                selected_year, selected_quarter = display_historical_disclosure_selector(etf_data['disclosure_dates'])
                
                if selected_year and selected_quarter:
                    if st.button("📊 Load Historical Disclosure", type="primary"):
                        with st.spinner(f"Loading Q{selected_quarter} {selected_year} data..."):
                            historical_data = fmp_client.get_fund_disclosure(
                                st.session_state.current_etf,
                                selected_year,
                                selected_quarter
                            )
                            
                            if historical_data and len(historical_data) > 0:
                                st.success(f"Loaded {len(historical_data)} historical records")
                                
                                # Display historical data
                                df_hist = pd.DataFrame(historical_data)
                                
                                # Select key columns
                                key_cols = ['date', 'symbol', 'name', 'balance', 'valUsd'] if 'name' in df_hist.columns else df_hist.columns[:5].tolist()
                                df_hist_display = df_hist[key_cols].head(50)
                                
                                # Format columns
                                if 'balance' in df_hist_display.columns:
                                    df_hist_display['balance'] = df_hist_display['balance'].apply(lambda x: f"{x:,.0f}")
                                if 'valUsd' in df_hist_display.columns:
                                    df_hist_display['valUsd'] = df_hist_display['valUsd'].apply(
                                        lambda x: f"${x/1e6:.2f}M" if x > 1e6 else f"${x/1e3:.2f}K"
                                    )
                                
                                st.dataframe(df_hist_display, use_container_width=True, hide_index=True)
                                
                                # Download historical data
                                csv_hist = df_hist.to_csv(index=False)
                                st.download_button(
                                    label="📥 Download Historical Data as CSV",
                                    data=csv_hist,
                                    file_name=f"{st.session_state.current_etf}_historical_Q{selected_quarter}_{selected_year}.csv",
                                    mime="text/csv",
                                    key="download_hist"
                                )
                            else:
                                st.warning(f"No historical data available for Q{selected_quarter} {selected_year}")
            
            with col2:
                # Show available periods
                st.write("**Available Periods:**")
                dates_df = pd.DataFrame(etf_data['disclosure_dates'])
                dates_df = dates_df.sort_values(['year', 'quarter'], ascending=False)
                st.dataframe(dates_df, use_container_width=True, hide_index=True)
                
                st.caption("💡 Compare historical periods to identify holding changes over time")
        
        st.markdown("---")
        
        # Institutional Ownership Section
        st.subheader("🏛️ Institutional Ownership")
        
        display_info_box(
            "📊 Who Owns This ETF?",
            "Institutional holders are organizations like pension funds, mutual funds, and investment firms "
            "that hold significant positions in this ETF. High institutional ownership can indicate confidence "
            "from professional investors.",
            "💼"
        )
        
        # Display current institutional holders
        col1, col2 = st.columns([4, 1])
        with col2:
            top_n_holders = st.number_input(
                "Top N:",
                min_value=5,
                max_value=20,
                value=10,
                key="top_n_inst_holders"
            )
        
        display_current_institutional_holders(st.session_state.current_etf, top_n=top_n_holders)
    
    else:
        st.info("No fund disclosure data available for this ETF.")

# TAB 7: AI Assistant (if enabled)
if config.ENABLE_AI_ASSISTANT:
    with tab7:
        st.header("🤖 AI Assistant")
        st.caption("Get AI-powered insights and answers about this ETF")
        
        try:
            display_ai_chat_interface(etf_data, ai_assistant)
        except Exception as e:
            st.error(f"AI Assistant Error: {str(e)}")


# Footer
st.markdown("---")
st.caption("⚠️ Disclaimer: This is for informational purposes only and should not be considered as financial advice.")

