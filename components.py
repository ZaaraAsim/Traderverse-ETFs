# Reusable UI Components for ETF Streamlit App

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from typing import List, Dict, Optional
import config
from api_client import fmp_client

try:
    import pycountry
    HAS_PYCOUNTRY = True
except ImportError:
    HAS_PYCOUNTRY = False


def display_metric_card(label: str, value: str, delta: Optional[str] = None, delta_color: str = "normal"):
    """Display a metric card with optional delta"""
    st.metric(label=label, value=value, delta=delta, delta_color=delta_color)


def display_etf_header(etf_info: Dict):
    """Display ETF header with key information"""
    if not etf_info:
        st.error("No ETF information available")
        return
    
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.title(f"🔷 {etf_info.get('name', 'N/A')}")
        st.caption(f"Symbol: {etf_info.get('symbol', 'N/A')} | {etf_info.get('etfCompany', 'N/A')}")
    
    with col2:
        nav = etf_info.get('nav', 0)
        st.metric("NAV", f"${nav:.2f}" if nav else "N/A")
    
    with col3:
        expense_ratio = etf_info.get('expenseRatio', 0)
        st.metric("Expense Ratio", f"{expense_ratio:.4f}%" if expense_ratio else "N/A")



def display_etf_description(etf_info: Dict):
    """Display ETF description and details"""
    if not etf_info:
        return
    
    st.subheader("📝 Description")
    description = etf_info.get('description', 'No description available.')
    st.write(description)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.write(f"**Asset Class:** {etf_info.get('assetClass', 'N/A')}")
        st.write(f"**Domicile:** {etf_info.get('domicile', 'N/A')}")
    
    with col2:
        st.write(f"**ISIN:** {etf_info.get('isin', 'N/A')}")
        st.write(f"**CUSIP:** {etf_info.get('securityCusip', 'N/A')}")
    
    with col3:
        website = etf_info.get('website', '')
        if website:
            st.markdown(f"**Website:** [Link]({website})")
        st.write(f"**NAV Currency:** {etf_info.get('navCurrency', 'N/A')}")


def plot_sector_allocation(sector_data: List[Dict], title: str = "Sector Allocation"):
    """Create a pie chart for sector allocation"""
    if not sector_data:
        st.info("No sector data available")
        return
    
    df = pd.DataFrame(sector_data)
    
    # Handle different possible field names
    if 'industry' in df.columns:
        labels = df['industry']
    elif 'sector' in df.columns:
        labels = df['sector']
    else:
        st.error("Invalid sector data format")
        return
    
    if 'exposure' in df.columns:
        values = df['exposure']
    elif 'weightPercentage' in df.columns:
        values = df['weightPercentage']
    else:
        st.error("Invalid weight data format")
        return
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.4,
        textinfo='label+percent',
        hovertemplate='<b>%{label}</b><br>Weight: %{value:.2f}%<extra></extra>',
        marker=dict(
            colors=px.colors.qualitative.Set3,
            line=dict(color='#000000', width=2)
        )
    )])
    
    fig.update_layout(
        title=title,
        template=config.CHART_TEMPLATE,
        height=config.CHART_HEIGHT,
        showlegend=True,
        legend=dict(
            orientation="v",
            yanchor="middle",
            y=0.5,
            xanchor="left",
            x=1.05
        )
    )
    
    st.plotly_chart(fig, use_container_width=True)


def plot_country_allocation(country_data: List[Dict]):
    """Create a bar chart for country allocation"""
    if not country_data:
        st.info("No country allocation data available")
        return
    
    df = pd.DataFrame(country_data)
    
    # Clean percentage strings
    if 'weightPercentage' in df.columns and isinstance(df['weightPercentage'].iloc[0], str):
        df['weightPercentage'] = df['weightPercentage'].str.rstrip('%').astype(float)
    
    fig = go.Figure(data=[go.Bar(
        x=df['country'],
        y=df['weightPercentage'],
        marker=dict(
            color=df['weightPercentage'],
            colorscale='Viridis',
            showscale=True,
            colorbar=dict(title="Weight %")
        ),
        hovertemplate='<b>%{x}</b><br>Weight: %{y:.2f}%<extra></extra>',
    )])
    
    fig.update_layout(
        title="Country Allocation",
        xaxis_title="Country",
        yaxis_title="Weight (%)",
        template=config.CHART_TEMPLATE,
        height=config.CHART_HEIGHT,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)


def get_iso_code(country_name: str) -> Optional[str]:
    """Convert country name to ISO-3 code using pycountry or manual mapping"""
    if not country_name:
        return None
    
    # Trying pycountry first if available
    if HAS_PYCOUNTRY:
        try:
            country = pycountry.countries.search_fuzzy(country_name)[0]
            return country.alpha_3
        except (LookupError, IndexError):
            pass
    
    # Manual mapping for common cases and special names
    country_to_iso = {
        "United States": "USA",
        "United Kingdom": "GBR",
        "South Korea": "KOR",
        "Russia": "RUS",
        "UAE": "ARE",
        "United Arab Emirates": "ARE",
        "China": "CHN",
        "Japan": "JPN",
        "Germany": "DEU",
        "France": "FRA",
        "Canada": "CAN",
        "India": "IND",
        "Brazil": "BRA",
        "Australia": "AUS",
        "Italy": "ITA",
        "Spain": "ESP",
        "Mexico": "MEX",
        "Netherlands": "NLD",
        "Switzerland": "CHE",
        "Taiwan": "TWN",
        "Sweden": "SWE",
        "Belgium": "BEL",
        "Poland": "POL",
        "Singapore": "SGP",
        "Thailand": "THA",
        "Indonesia": "IDN",
        "South Africa": "ZAF",
        "Turkey": "TUR",
        "Argentina": "ARG",
        "Chile": "CHL",
        "Colombia": "COL",
        "Peru": "PER",
        "Philippines": "PHL",
        "Malaysia": "MYS",
        "New Zealand": "NZL",
        "Norway": "NOR",
        "Denmark": "DNK",
        "Finland": "FIN",
        "Ireland": "IRL",
        "Portugal": "PRT",
        "Greece": "GRC",
        "Israel": "ISR",
        "Saudi Arabia": "SAU",
        "Egypt": "EGY",
        "Nigeria": "NGA",
        "Hong Kong": "HKG",
        "Vietnam": "VNM",
        "Czech Republic": "CZE",
        "Hungary": "HUN",
        "Romania": "ROU",
        "Ukraine": "UKR",
        "Kazakhstan": "KAZ",
        "Qatar": "QAT",
        "Kuwait": "KWT",
        "Oman": "OMN",
        "Bahrain": "BHR",
        "Jordan": "JOR",
        "Morocco": "MAR",
        "Kenya": "KEN",
        "Ghana": "GHA",
        "Tunisia": "TUN",
        "Pakistan": "PAK",
        "Bangladesh": "BGD",
        "Sri Lanka": "LKA",
        "Myanmar": "MMR",
        "Cambodia": "KHM",
        "Laos": "LAO",
        "Mongolia": "MNG",
        "Nepal": "NPL",
        "Bhutan": "BTN",
        "Maldives": "MDV",
        "Brunei": "BRN",
        "East Timor": "TLS",
        "Papua New Guinea": "PNG",
        "Fiji": "FJI",
        "Samoa": "WSM",
        "Tonga": "TON",
        "Vanuatu": "VUT",
        "Solomon Islands": "SLB",
        "New Caledonia": "NCL",
        "French Polynesia": "PYF",
        "Guam": "GUM",
        "Northern Mariana Islands": "MNP",
        "American Samoa": "ASM",
        "Puerto Rico": "PRI",
        "U.S. Virgin Islands": "VIR",
        "British Virgin Islands": "VGB",
        "Cayman Islands": "CYM",
        "Bermuda": "BMU",
        "Bahamas": "BHS",
        "Barbados": "BRB",
        "Jamaica": "JAM",
        "Trinidad and Tobago": "TTO",
        "Guyana": "GUY",
        "Suriname": "SUR",
        "French Guiana": "GUF",
        "Belize": "BLZ",
        "Costa Rica": "CRI",
        "Panama": "PAN",
        "Honduras": "HND",
        "Nicaragua": "NIC",
        "El Salvador": "SLV",
        "Guatemala": "GTM",
        "Cuba": "CUB",
        "Haiti": "HTI",
        "Dominican Republic": "DOM",
        "Ecuador": "ECU",
        "Venezuela": "VEN",
        "Bolivia": "BOL",
        "Paraguay": "PRY",
        "Uruguay": "URY",
        "Falkland Islands": "FLK",
        "Greenland": "GRL",
        "Iceland": "ISL",
        "Faroe Islands": "FRO",
        "Luxembourg": "LUX",
        "Monaco": "MCO",
        "Liechtenstein": "LIE",
        "Andorra": "AND",
        "San Marino": "SMR",
        "Vatican City": "VAT",
        "Malta": "MLT",
        "Cyprus": "CYP",
        "Albania": "ALB",
        "Bosnia and Herzegovina": "BIH",
        "Croatia": "HRV",
        "Serbia": "SRB",
        "Montenegro": "MNE",
        "North Macedonia": "MKD",
        "Slovenia": "SVN",
        "Slovakia": "SVK",
        "Bulgaria": "BGR",
        "Estonia": "EST",
        "Latvia": "LVA",
        "Lithuania": "LTU",
        "Belarus": "BLR",
        "Moldova": "MDA",
        "Georgia": "GEO",
        "Armenia": "ARM",
        "Azerbaijan": "AZE",
        "Kyrgyzstan": "KGZ",
        "Tajikistan": "TJK",
        "Turkmenistan": "TKM",
        "Uzbekistan": "UZB",
        "Afghanistan": "AFG",
        "Iran": "IRN",
        "Iraq": "IRQ",
        "Syria": "SYR",
        "Lebanon": "LBN",
        "Yemen": "YEM",
        "Oman": "OMN",
        "Yemen": "YEM",
    }
    
    return country_to_iso.get(country_name, None)


def plot_country_allocation_map(country_data: List[Dict], symbol: str = ""):
    """Create a choropleth world map showing country allocation with natural earth styling and annotations"""
    if not country_data:
        st.info("No country allocation data available")
        return
    
    # Prepare data
    df = pd.DataFrame(country_data)
    
    # Clean percentage strings
    if 'weightPercentage' in df.columns and isinstance(df['weightPercentage'].iloc[0], str):
        df['weightPercentage'] = df['weightPercentage'].str.rstrip('%').astype(float)
    
    # Filter out "Others" category for map view - each country should be named
    df = df[df['country'].str.lower() != 'others'].copy()
    
    if df.empty:
        st.info("No country-specific allocation data available for map view")
        return
    
    # Map country names to ISO codes
    df['ISO'] = df['country'].apply(get_iso_code)
    
    # Filter out countries without ISO codes
    df_mapped = df[df['ISO'].notna()].copy()
    
    if df_mapped.empty:
        st.warning("Could not map country names to ISO codes. Using bar chart instead.")
        plot_country_allocation(country_data)
        return
    
    # Create custom hover text
    df_mapped['hover_text'] = df_mapped.apply(
        lambda row: f"<b>{row['country']}</b><br>Allocation: {row['weightPercentage']:.2f}%", 
        axis=1
    )
    
    # Create choropleth map with natural earth colors
    fig = px.choropleth(
        df_mapped,
        locations='ISO',
        color='weightPercentage',
        hover_name='country',
        hover_data={'weightPercentage': ':.2f', 'ISO': False},
        color_continuous_scale=[
            [0.0, '#2c5f2d'],    # Dark green for low allocation
            [0.2, '#5a9c5b'],    # Medium green
            [0.4, '#97d494'],    # Light green
            [0.6, '#f7dc6f'],    # Yellow
            [0.8, '#f39c12'],    # Orange
            [1.0, '#e74c3c']     # Red for high allocation
        ],
        range_color=(0, max(df_mapped['weightPercentage'].max(), 1)),
        labels={'weightPercentage': 'Allocation %'},
        title=f"Geographic Allocation - {symbol}" if symbol else "Geographic Allocation",
        projection='natural earth'
    )
    
    fig.update_layout(
        template=config.CHART_TEMPLATE,
        height=650,
        geo=dict(
            showframe=False,
            showcoastlines=True,
            coastlinecolor='#34495e',
            projection_type='natural earth',
            landcolor='#5d6d5a',      # Natural earthy green (like vegetation)
            oceancolor='#2c5f6f',     # Deep ocean blue
            lakecolor='#2c5f6f',      # Lake color matching ocean
            showland=True,
            showocean=True,
            showcountries=True,
            countrycolor='#34495e',   # Subtle country borders
            countrywidth=0.5
        ),
        coloraxis_colorbar=dict(
            title=dict(text="Allocation %", font=dict(size=14)),
            tickfont=dict(size=12),
            len=0.7,
            thickness=15
        ),
        plot_bgcolor='#1a1a1a',
        title_font_size=16
    )
    
    # Update hover template for better display
    fig.update_traces(
        hovertemplate='<b>%{hovertext}</b><br><b>Allocation:</b> %{z:.2f}%<extra></extra>'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Show unmapped countries if any
    unmapped = df[df['ISO'].isna()]
    if not unmapped.empty:
        with st.expander("⚠️ Countries not shown on map (unmapped)"):
            st.dataframe(unmapped[['country', 'weightPercentage']], hide_index=True)


def display_holdings_table(holdings_data: List[Dict], max_rows: int = 20):
    """Display top holdings in a formatted table"""
    if not holdings_data:
        st.info("No holdings data available")
        return
    
    df = pd.DataFrame(holdings_data)
    
    # Select relevant columns
    display_columns = []
    if 'asset' in df.columns:
        display_columns.append('asset')
    if 'name' in df.columns:
        display_columns.append('name')
    if 'weightPercentage' in df.columns:
        display_columns.append('weightPercentage')
    if 'sharesNumber' in df.columns:
        display_columns.append('sharesNumber')
    if 'marketValue' in df.columns:
        display_columns.append('marketValue')
    
    df_display = df[display_columns].head(max_rows)
    
    # Format columns
    if 'weightPercentage' in df_display.columns:
        df_display['weightPercentage'] = df_display['weightPercentage'].apply(lambda x: f"{x:.2f}%")
    if 'sharesNumber' in df_display.columns:
        df_display['sharesNumber'] = df_display['sharesNumber'].apply(lambda x: f"{x:,.0f}")
    if 'marketValue' in df_display.columns:
        df_display['marketValue'] = df_display['marketValue'].apply(
            lambda x: f"${x/1e9:.2f}B" if x > 1e9 else f"${x/1e6:.2f}M"
        )
    
    # Rename columns for better display
    column_rename = {
        'asset': 'Ticker',
        'name': 'Name',
        'weightPercentage': 'Weight',
        'sharesNumber': 'Shares',
        'marketValue': 'Market Value'
    }
    df_display = df_display.rename(columns=column_rename)
    
    st.dataframe(df_display, use_container_width=True, hide_index=True)


def plot_top_holdings_bar(holdings_data: List[Dict], top_n: int = 10):
    """Create a horizontal bar chart for top holdings"""
    if not holdings_data:
        return
    
    df = pd.DataFrame(holdings_data)
    df_top = df.nlargest(top_n, 'weightPercentage')
    
    fig = go.Figure(data=[go.Bar(
        y=df_top['asset'],
        x=df_top['weightPercentage'],
        orientation='h',
        marker=dict(
            color=df_top['weightPercentage'],
            colorscale='Blues',
            showscale=False
        ),
        text=df_top['weightPercentage'].apply(lambda x: f"{x:.2f}%"),
        textposition='outside',
        hovertemplate='<b>%{y}</b><br>Weight: %{x:.2f}%<extra></extra>',
    )])
    
    fig.update_layout(
        title=f"Top {top_n} Holdings by Weight",
        xaxis_title="Weight (%)",
        yaxis_title="",
        template=config.CHART_TEMPLATE,
        height=400,
        yaxis=dict(autorange="reversed")
    )
    
    st.plotly_chart(fig, use_container_width=True)


def display_fund_disclosures(disclosure_data: List[Dict], max_rows: int = 20):
    """Display fund disclosure holders"""
    if not disclosure_data:
        st.info("No disclosure data available")
        return
    
    df = pd.DataFrame(disclosure_data)
    
    # Select and format columns
    display_cols = ['holder', 'shares', 'dateReported', 'change', 'weightPercent'] if 'holder' in df.columns else df.columns.tolist()
    df_display = df[display_cols].head(max_rows)
    
    if 'shares' in df_display.columns:
        df_display['shares'] = df_display['shares'].apply(lambda x: f"{x:,.0f}")
    if 'weightPercent' in df_display.columns:
        df_display['weightPercent'] = df_display['weightPercent'].apply(lambda x: f"{x:.4f}%")
    if 'change' in df_display.columns:
        df_display['change'] = df_display['change'].apply(lambda x: f"{x:,.0f}")
    
    # Rename columns
    column_rename = {
        'holder': 'Fund Holder',
        'shares': 'Shares',
        'dateReported': 'Date Reported',
        'change': 'Change',
        'weightPercent': 'Weight %'
    }
    df_display = df_display.rename(columns=column_rename)
    
    st.dataframe(df_display, use_container_width=True, hide_index=True)


def create_summary_stats_grid(holdings_data: List[Dict]):
    """Create a grid showing summary statistics of holdings"""
    if not holdings_data:
        return
    
    df = pd.DataFrame(holdings_data)
    
    total_holdings = len(df)
    total_weight = df['weightPercentage'].sum() if 'weightPercentage' in df.columns else 0
    top_10_weight = df.nlargest(10, 'weightPercentage')['weightPercentage'].sum() if 'weightPercentage' in df.columns else 0
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Holdings", f"{total_holdings}")
    
    with col2:
        st.metric("Top 10 Weight", f"{top_10_weight:.2f}%")
    
    with col3:
        concentration = "High" if top_10_weight > 50 else "Medium" if top_10_weight > 30 else "Low"
        st.metric("Concentration", concentration)


def display_info_box(title: str, content: str, icon: str = "ℹ️"):
    """Display an information box"""
    st.info(f"{icon} **{title}**\n\n{content}")


def display_asset_exposure_table(exposure_data: List[Dict], max_rows: int = 20):
    """Display which ETFs hold specific assets"""
    if not exposure_data:
        st.info("No asset exposure data available")
        return
    
    df = pd.DataFrame(exposure_data)
    
    # Select and format columns
    display_cols = []
    if 'symbol' in df.columns:
        display_cols.append('symbol')
    if 'asset' in df.columns:
        display_cols.append('asset')
    if 'sharesNumber' in df.columns:
        display_cols.append('sharesNumber')
    if 'weightPercentage' in df.columns:
        display_cols.append('weightPercentage')
    if 'marketValue' in df.columns:
        display_cols.append('marketValue')
    
    df_display = df[display_cols].head(max_rows)
    
    # Format columns
    if 'weightPercentage' in df_display.columns:
        df_display['weightPercentage'] = df_display['weightPercentage'].apply(lambda x: f"{x:.2f}%")
    if 'sharesNumber' in df_display.columns:
        df_display['sharesNumber'] = df_display['sharesNumber'].apply(lambda x: f"{x:,.0f}")
    if 'marketValue' in df_display.columns and df_display['marketValue'].sum() > 0:
        df_display['marketValue'] = df_display['marketValue'].apply(
            lambda x: f"${x/1e6:.2f}M" if x > 1e6 else f"${x/1e3:.2f}K" if x > 0 else "N/A"
        )
    
    # Rename columns
    column_rename = {
        'symbol': 'ETF Symbol',
        'asset': 'Asset Ticker',
        'sharesNumber': 'Shares',
        'weightPercentage': 'Weight',
        'marketValue': 'Market Value'
    }
    df_display = df_display.rename(columns=column_rename)
    
    st.dataframe(df_display, use_container_width=True, hide_index=True)


def display_fund_search_interface():
    """Display fund search with sample searches"""
    st.subheader("🔍 Search Mutual Funds & ETFs by Name")
    
    # Initialize session state for search query persistence
    if 'fund_search_query' not in st.session_state:
        st.session_state.fund_search_query = ""
    
    # Sample searches
    st.caption("Quick Search Examples:")
    sample_searches = [
        "Vanguard",
        "Fidelity",
        "SPDR",
        "iShares",
        "Federated Hermes Government Income Securities, Inc."
    ]
    
    cols = st.columns(5)
    selected_sample = None
    for idx, sample in enumerate(sample_searches):
        with cols[idx]:
            if st.button(f"📌 {sample}", key=f"sample_{idx}", use_container_width=True):
                selected_sample = sample
                st.session_state.fund_search_query = sample  # Store in session state
    
    # Search input - use session state as default value
    search_query = st.text_input(
        "Enter fund name:",
        value=selected_sample if selected_sample else st.session_state.fund_search_query,
        placeholder="e.g., Vanguard, Fidelity, SPDR...",
        key="fund_search_input"
    )
    
    # Update session state with current search query
    if search_query:
        st.session_state.fund_search_query = search_query
    
    return search_query


def display_historical_disclosure_selector(available_dates: List[Dict]):
    """Display year and quarter selector for historical disclosures"""
    if not available_dates:
        return None, None
    
    df_dates = pd.DataFrame(available_dates)
    df_dates = df_dates.sort_values(['year', 'quarter'], ascending=False)
    
    years = sorted(df_dates['year'].unique(), reverse=True)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        selected_year = st.selectbox("Select Year", years, key="hist_year")
    
    with col2:
        quarters = df_dates[df_dates['year'] == selected_year]['quarter'].unique()
        selected_quarter = st.selectbox("Select Quarter", sorted(quarters, reverse=True), key="hist_quarter")
    
    return selected_year, selected_quarter


def display_ai_chat_interface(etf_data: Dict, ai_assistant):
    """Display AI-powered chat interface"""
    import config
    
    if not config.ENABLE_AI_ASSISTANT:
        st.info("🤖 AI Assistant is currently disabled. Enable it in config.py")
        return
    
    st.subheader("🤖 AI Assistant")
    st.caption("Ask me anything about this ETF!")
    
    # Initialize conversation history in session state
    if 'ai_conversation' not in st.session_state:
        st.session_state.ai_conversation = []
    
    # Quick action buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📊 Get Summary", use_container_width=True):
            with st.spinner("AI is analyzing..."):
                summary = ai_assistant.get_etf_summary(etf_data)
                st.session_state.ai_conversation.append({
                    "question": "Get ETF Summary",
                    "answer": summary
                })
    
    with col2:
        if st.button("💡 Key Insights", use_container_width=True):
            with st.spinner("AI is thinking..."):
                insights = ai_assistant.get_investment_insights(etf_data)
                st.session_state.ai_conversation.append({
                    "question": "Key Investment Insights",
                    "answer": insights
                })
    
    with col3:
        if st.button("🔄 Clear Chat", use_container_width=True):
            st.session_state.ai_conversation = []
            st.rerun()
    
    st.markdown("---")
    
    # Display suggested questions
    with st.expander("💭 Suggested Questions", expanded=False):
        suggestions = ai_assistant.suggest_questions(etf_data)
        st.caption("Click any question to ask:")
        
        for idx, suggestion in enumerate(suggestions):
            if st.button(f"• {suggestion}", key=f"suggest_{idx}", use_container_width=True):
                with st.spinner("AI is answering..."):
                    answer = ai_assistant.ask_question(suggestion, etf_data)
                    st.session_state.ai_conversation.append({
                        "question": suggestion,
                        "answer": answer
                    })
                    st.rerun()
    
    # Chat interface
    user_question = st.text_input(
        "Ask your question:",
        placeholder="e.g., What are the risks of this ETF?",
        key="ai_question_input"
    )
    
    if st.button("🚀 Ask AI", type="primary"):
        if user_question:
            with st.spinner("🤖 AI is thinking..."):
                answer = ai_assistant.ask_question(user_question, etf_data)
                st.session_state.ai_conversation.append({
                    "question": user_question,
                    "answer": answer
                })
                st.rerun()
        else:
            st.warning("Please enter a question!")
    
    # Display conversation history
    if st.session_state.ai_conversation:
        st.markdown("---")
        st.subheader("💬 Conversation History")
        
        for idx, conv in enumerate(reversed(st.session_state.ai_conversation)):
            with st.container():
                st.markdown(f"**🙋 You:** {conv['question']}")
                st.info(f"**🤖 AI:** {conv['answer']}")
                st.markdown("---")


def plot_institutional_ownership_trends(symbol: str, disclosure_dates: List[Dict], 
                                       metric: str = "value", top_n: int = 5):
    """
    Create area chart showing institutional ownership over time
    
    Args:
        symbol: ETF symbol
        disclosure_dates: List of available quarters
        metric: 'value' (USD), 'shares' (number), or 'holders' (count)
        top_n: Number of top holders to show
    """
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    from market_data import fetch_all_quarterly_disclosures
    from api_client import fmp_client
    import config
    
    # Fetch data for all available quarters
    with st.spinner("Loading historical ownership data..."):
        quarterly_data = fetch_all_quarterly_disclosures(symbol, disclosure_dates)
    
    if not quarterly_data:
        st.warning("No historical data available for chart")
        return
    
    # Process data based on metric
    if metric == "value":
        # Aggregate by holder, sum values per quarter
        holder_timeline = {}
        
        for period_data in quarterly_data:
            period = period_data['period']
            
            for holding in period_data['holdings']:
                holder = holding.get('holder', 'Unknown')
                value = holding.get('valUsd', 0) if holding.get('valUsd') else 0
                
                if holder not in holder_timeline:
                    holder_timeline[holder] = {}
                
                holder_timeline[holder][period] = holder_timeline[holder].get(period, 0) + value
        
        # Get top N holders by average value
        avg_values = {holder: sum(values.values()) / len(values) 
                     for holder, values in holder_timeline.items() if values}
        
        if not avg_values:
            st.warning("No value data available")
            return
            
        top_holders = sorted(avg_values.items(), key=lambda x: x[1], reverse=True)[:top_n]
        
        # Create figure
        fig = go.Figure()
        
        periods = [pd['period'] for pd in quarterly_data]
        
        for holder, _ in top_holders:
            values = [holder_timeline[holder].get(period, 0) / 1e6 for period in periods]
            
            fig.add_trace(go.Scatter(
                x=periods,
                y=values,
                name=holder[:30] + "..." if len(holder) > 30 else holder,
                mode='lines',
                stackgroup='one',  # Creates stacked area effect
                line=dict(width=2),
                hovertemplate=(
                    f"<b>{holder[:30]}</b><br>" +
                    "Period: %{x}<br>" +
                    "Value: $%{y:.2f}M<br>" +
                    "<extra></extra>"
                )
            ))
        
        fig.update_layout(
            title=f"Top {top_n} Institutional Holders - Value Over Time",
            xaxis_title="Quarter",
            yaxis_title="Holdings Value ($ Millions)",
            hovermode='x unified',
            template=config.CHART_TEMPLATE,
            height=450,
            showlegend=True,
            legend=dict(
                orientation="v",
                yanchor="top",
                y=1,
                xanchor="left",
                x=1.05
            )
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    elif metric == "shares":
        # Similar logic but for shares
        holder_timeline = {}
        
        for period_data in quarterly_data:
            period = period_data['period']
            
            for holding in period_data['holdings']:
                holder = holding.get('holder', 'Unknown')
                shares = holding.get('shares', 0) if holding.get('shares') else 0
                
                if holder not in holder_timeline:
                    holder_timeline[holder] = {}
                
                holder_timeline[holder][period] = holder_timeline[holder].get(period, 0) + shares
        
        # Get top N holders
        avg_shares = {holder: sum(values.values()) / len(values) 
                     for holder, values in holder_timeline.items() if values}
        
        if not avg_shares:
            st.warning("No shares data available")
            return
            
        top_holders = sorted(avg_shares.items(), key=lambda x: x[1], reverse=True)[:top_n]
        
        fig = go.Figure()
        periods = [pd['period'] for pd in quarterly_data]
        
        for holder, _ in top_holders:
            shares = [holder_timeline[holder].get(period, 0) / 1e6 for period in periods]
            
            fig.add_trace(go.Scatter(
                x=periods,
                y=shares,
                name=holder[:30] + "..." if len(holder) > 30 else holder,
                mode='lines',
                stackgroup='one',
                line=dict(width=2),
                hovertemplate=(
                    f"<b>{holder[:30]}</b><br>" +
                    "Period: %{x}<br>" +
                    "Shares: %{y:.2f}M<br>" +
                    "<extra></extra>"
                )
            ))
        
        fig.update_layout(
            title=f"Top {top_n} Institutional Holders - Shares Over Time",
            xaxis_title="Quarter",
            yaxis_title="Shares Held (Millions)",
            template=config.CHART_TEMPLATE,
            height=450,
            showlegend=True,
            hovermode='x unified'
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    elif metric == "holders":
        # Count total number of unique holders per quarter
        holder_counts = []
        total_values = []
        
        for period_data in quarterly_data:
            unique_holders = set(h.get('holder') for h in period_data['holdings'] if h.get('holder'))
            total_value = sum(h.get('valUsd', 0) for h in period_data['holdings'] if h.get('valUsd'))
            
            holder_counts.append(len(unique_holders))
            total_values.append(total_value / 1e9)  # Convert to billions
        
        # Create dual-axis chart
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        periods = [pd['period'] for pd in quarterly_data]
        
        # Number of holders (primary y-axis)
        fig.add_trace(
            go.Scatter(
                x=periods,
                y=holder_counts,
                name="Number of Holders",
                mode='lines+markers',
                line=dict(color='#6C5CE7', width=3),
                fill='tozeroy',
                fillcolor='rgba(108, 92, 231, 0.2)'
            ),
            secondary_y=False
        )
        
        # Total value (secondary y-axis)
        fig.add_trace(
            go.Scatter(
                x=periods,
                y=total_values,
                name="Total Value",
                mode='lines+markers',
                line=dict(color='#00B894', width=3, dash='dash')
            ),
            secondary_y=True
        )
        
        fig.update_xaxes(title_text="Quarter")
        fig.update_yaxes(title_text="Number of Institutional Holders", secondary_y=False)
        fig.update_yaxes(title_text="Total Value ($ Billions)", secondary_y=True)
        
        fig.update_layout(
            title="Institutional Ownership Growth",
            template=config.CHART_TEMPLATE,
            height=450,
            hovermode='x unified'
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Add insights below chart
    if quarterly_data and len(quarterly_data) > 0:
        latest = quarterly_data[-1]
        previous = quarterly_data[-2] if len(quarterly_data) > 1 else None
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            latest_holders = len(set(h.get('holder') for h in latest['holdings'] if h.get('holder')))
            prev_holders = len(set(h.get('holder') for h in previous['holdings'] if h.get('holder'))) if previous else latest_holders
            change = latest_holders - prev_holders
            
            st.metric(
                "Total Holders",
                f"{latest_holders:,}",
                f"{change:+d} from previous quarter"
            )
        
        with col2:
            latest_value = sum(h.get('valUsd', 0) for h in latest['holdings'] if h.get('valUsd')) / 1e9
            prev_value = sum(h.get('valUsd', 0) for h in previous['holdings'] if h.get('valUsd')) / 1e9 if previous else latest_value
            pct_change = ((latest_value - prev_value) / prev_value * 100) if prev_value > 0 else 0
            
            st.metric(
                "Total Value",
                f"${latest_value:.2f}B",
                f"{pct_change:+.1f}%"
            )
        
        with col3:
            # Find largest holder
            holder_totals = {}
            for holding in latest['holdings']:
                holder = holding.get('holder', 'Unknown')
                if holder and holding.get('valUsd'):
                    holder_totals[holder] = holder_totals.get(holder, 0) + holding.get('valUsd', 0)
            
            if holder_totals:
                largest_holder = max(holder_totals.items(), key=lambda x: x[1])
                pct_of_total = (largest_holder[1] / (latest_value * 1e9) * 100) if latest_value > 0 else 0
                
                st.metric(
                    "Largest Holder",
                    largest_holder[0][:20] + "..." if len(largest_holder[0]) > 20 else largest_holder[0],
                    f"{pct_of_total:.1f}% of total"
                )


def display_market_summary_cards(summary: Dict):
    """Display market summary in card format"""
    if not summary:
        st.warning("No market summary data available")
        return
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "🔥 Top Gainer",
            summary['topGainer']['symbol'],
            f"+{summary['topGainer']['change_percent']:.2f}%"
        )
    
    with col2:
        st.metric(
            "❄️ Top Loser", 
            summary['topLoser']['symbol'],
            f"{summary['topLoser']['change_percent']:.2f}%"
        )
    
    with col3:
        volume_m = summary['mostActive']['volume'] / 1e6
        st.metric(
            "📊 Most Active",
            summary['mostActive']['symbol'],
            f"{volume_m:.1f}M vol"
        )
    
    with col4:
        st.metric(
            "📈 Market Avg",
            f"{summary['gainers']} ↑ / {summary['losers']} ↓",
            f"{summary['avgChange']:+.2f}%"
        )


def display_top_movers_section(gainers: List[Dict], losers: List[Dict]):
    """Display top gainers and losers side by side"""
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🔥 Top Gainers")
        if gainers:
            for etf in gainers:
                st.metric(
                    label=f"{etf['symbol']}",
                    value=f"${etf.get('price', 0):.2f}",
                    delta=f"+{etf.get('change_percent', 0):.2f}%"
                )
        else:
            st.info("No gainers data available")
    
    with col2:
        st.subheader("❄️ Top Losers")
        if losers:
            for etf in losers:
                st.metric(
                    label=f"{etf['symbol']}",
                    value=f"${etf.get('price', 0):.2f}",
                    delta=f"{etf.get('change_percent', 0):.2f}%"
                )
        else:
            st.info("No losers data available")


def display_category_table(quotes: List[Dict], category_name: str):
    """Display ETF table for a specific category"""
    import time
    
    if not quotes:
        st.info(f"No data available for {category_name}")
        return
    
    # Calculate percentage change
    for quote in quotes:
        if quote.get('price') and quote.get('change'):
            old_price = quote['price'] - quote['change']
            if old_price != 0:
                quote['change_percent'] = (quote['change'] / old_price) * 100
            else:
                quote['change_percent'] = 0
        else:
            quote['change_percent'] = 0
    
    df = pd.DataFrame(quotes)
    
    # Select only available columns
    selected_cols = ['symbol', 'price', 'change', 'change_percent', 'volume']
    column_mapping = {
        'symbol': 'Symbol',
        'price': 'Price',
        'change': 'Change ($)',
        'change_percent': 'Change %',
        'volume': 'Volume'
    }
    
    df = df[selected_cols].copy()
    df = df.rename(columns=column_mapping)
    
    # Format columns
    if 'Price' in df.columns:
        df['Price'] = df['Price'].apply(lambda x: f"${x:.2f}" if pd.notna(x) else "N/A")
    if 'Change ($)' in df.columns:
        df['Change ($)'] = df['Change ($)'].apply(lambda x: f"${x:+.2f}" if pd.notna(x) else "$0.00")
    if 'Change %' in df.columns:
        df['Change %'] = df['Change %'].apply(lambda x: f"{x:+.2f}%" if pd.notna(x) else "0.00%")
    if 'Volume' in df.columns:
        df['Volume'] = df['Volume'].apply(lambda x: f"{x/1e6:.1f}M" if pd.notna(x) and x > 1e6 else (f"{x/1e3:.1f}K" if pd.notna(x) else "N/A"))
    
    st.dataframe(df, use_container_width=True, hide_index=True, height=300)
    
    # Add Load buttons
    if 'Symbol' in df.columns and len(df) > 0:
        st.caption("💡 Click a symbol to load its detailed analysis:")
        cols = st.columns(min(len(df), 6))
        for idx, (_, row) in enumerate(df.head(6).iterrows()):
            with cols[idx]:
                symbol = str(row['Symbol']).strip()
                if st.button(f"📊 {symbol}", key=f"load_{category_name}_{symbol}_{idx}", use_container_width=True):
                    st.session_state.current_etf = symbol
                    st.session_state.etf_data = None
                    st.success(f"Loading {symbol}...")
                    time.sleep(0.3)
                    st.rerun()


def plot_multi_etf_comparison(comparison_data: pd.DataFrame, selected_symbols: List[str]):
    """Create interactive multi-ETF performance comparison chart"""
    import plotly.graph_objects as go
    import config
    
    if comparison_data.empty:
        st.warning("No comparison data available")
        return
    
    fig = go.Figure()
    
    # Add a line for each ETF
    colors = ['#6C5CE7', '#00B894', '#FDCB6E', '#FF7675', '#74B9FF', '#FD79A8']
    
    for idx, symbol in enumerate(selected_symbols):
        symbol_data = comparison_data[comparison_data['symbol'] == symbol]
        
        if not symbol_data.empty:
            color = colors[idx % len(colors)]
            
            fig.add_trace(go.Scatter(
                x=symbol_data['date'],
                y=symbol_data['performance'],
                mode='lines',
                name=symbol,
                line=dict(width=3, color=color),
                hovertemplate=(
                    f"<b>{symbol}</b><br>" +
                    "Date: %{x|%Y-%m-%d}<br>" +
                    "Performance: %{y:.2f}%<br>" +
                    "<extra></extra>"
                )
            ))
    
    fig.update_layout(
        title="ETF Performance Comparison (Normalized % Change from Start)",
        xaxis_title="Date",
        yaxis_title="Performance (%)",
        hovermode='x unified',
        template=config.CHART_TEMPLATE,
        height=500,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    # Add zero line
    fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
    
    st.plotly_chart(fig, use_container_width=True)


def plot_volume_vs_performance_scatter(all_quotes: List[Dict]):
    """Scatter plot showing volume vs daily change"""
    import plotly.express as px
    import config
    
    if not all_quotes:
        st.warning("No data available")
        return
    
    df = pd.DataFrame(all_quotes)
    
    # Calculate percentage change from absolute change and price
    df['change_percent'] = (df['change'] / (df['price'] - df['change'])) * 100
    
    # Filter valid data
    df = df[(df['volume'] > 0) & (df['change_percent'].notna())]
    
    if df.empty:
        st.info("No volume/performance data available")
        return
    
    fig = px.scatter(
        df.head(200),  # Limit to top 200 for performance
        x='volume', 
        y='change_percent',
        hover_data=['symbol', 'price', 'change'],
        title='ETF Trading Volume vs Daily Performance',
        labels={
            'volume': 'Trading Volume',
            'change_percent': 'Daily Change (%)',
            'price': 'Price',
            'change': 'Change ($)'
        },
        color='change_percent',
        color_continuous_scale='RdYlGn',
        color_continuous_midpoint=0
    )
    
    fig.update_xaxes(type='log')  # Log scale for volume
    fig.update_layout(
        template=config.CHART_TEMPLATE,
        height=500
    )
    
    st.plotly_chart(fig, use_container_width=True)


def plot_top_bottom_performers(all_quotes: List[Dict], n: int = 5):
    """Horizontal bar chart of best and worst performers"""
    import plotly.graph_objects as go
    import config
    
    if not all_quotes:
        st.warning("No data available")
        return
    
    # Calculate percentage change
    for quote in all_quotes:
        if quote.get('price') and quote.get('change'):
            old_price = quote['price'] - quote['change']
            if old_price != 0:
                quote['change_percent'] = (quote['change'] / old_price) * 100
            else:
                quote['change_percent'] = 0
        else:
            quote['change_percent'] = 0
    
    # Filter valid quotes
    valid_quotes = [q for q in all_quotes if q.get('change_percent') is not None]
    
    if not valid_quotes:
        st.info("No performance data available")
        return
    
    # Sort by performance
    sorted_quotes = sorted(valid_quotes, key=lambda x: x.get('change_percent', 0))
    
    bottom_n = sorted_quotes[:n]
    top_n = sorted_quotes[-n:][::-1]
    
    combined = bottom_n + top_n
    
    symbols = [q['symbol'] for q in combined]
    changes = [q['change_percent'] for q in combined]
    colors = ['#FF7675' if c < 0 else '#00B894' for c in changes]
    
    fig = go.Figure(go.Bar(
        y=symbols,
        x=changes,
        orientation='h',
        marker_color=colors,
        text=[f"{c:+.2f}%" for c in changes],
        textposition='auto',
        hovertemplate=(
            "<b>%{y}</b><br>" +
            "Change: %{x:.2f}%<br>" +
            "<extra></extra>"
        )
    ))
    
    fig.update_layout(
        title=f'Top {n} Gainers and Losers Today',
        xaxis_title='Daily Change (%)',
        yaxis_title='ETF Symbol',
        template=config.CHART_TEMPLATE,
        height=700,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)


def plot_market_heatmap(all_quotes: List[Dict]):
    """Treemap showing ETF market performance"""
    import plotly.express as px
    import config
    
    if not all_quotes:
        st.warning("No data available")
        return
    
    # Calculate percentage change
    for quote in all_quotes:
        if quote.get('price') and quote.get('change'):
            old_price = quote['price'] - quote['change']
            if old_price != 0:
                quote['change_percent'] = (quote['change'] / old_price) * 100
            else:
                quote['change_percent'] = 0
        else:
            quote['change_percent'] = 0
    
    df = pd.DataFrame(all_quotes)
    df = df[df['change_percent'].notna()].head(100)  # Top 100
    
    if df.empty:
        st.info("No heatmap data available")
        return
    
    df['abs_change'] = df['change_percent'].abs() + 0.1  # Add small value to avoid zero sizes
    
    fig = px.treemap(
        df,
        path=[px.Constant("ETF Market"), 'symbol'],
        values='abs_change',
        color='change_percent',
        color_continuous_scale='RdYlGn',
        color_continuous_midpoint=0,
        title='ETF Market Heatmap - Today\'s Performance',
        hover_data={'symbol': True, 'price': True, 'change_percent': ':.2f'}
    )
    
    fig.update_traces(
        textposition='middle center',
        textfont_size=12
    )
    
    fig.update_layout(
        template=config.CHART_TEMPLATE,
        height=600
    )
    
    st.plotly_chart(fig, use_container_width=True)


def display_current_institutional_holders(symbol: str, top_n: int = 10):
    """Display current institutional holders in a simple bar chart"""
    import plotly.graph_objects as go
    from api_client import fmp_client
    import config
    
    with st.spinner("Loading institutional holders..."):
        holders_data = fmp_client.get_fund_disclosure_holders_latest(symbol)
    
    if not holders_data:
        st.info("📊 No institutional holder data available for this ETF")
        st.caption("This may be a newer ETF or one without required SEC filings.")
        return
    
    # Sort by shares
    sorted_holders = sorted(holders_data, key=lambda x: x.get('shares', 0), reverse=True)[:top_n]
    
    if not sorted_holders:
        st.warning("No holder data to display")
        return
    
    # Create horizontal bar chart
    holders = [h.get('holder', 'Unknown')[:40] for h in sorted_holders]
    shares = [h.get('shares', 0) / 1e6 for h in sorted_holders]
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        y=holders,
        x=shares,
        orientation='h',
        marker=dict(
            color=shares,
            colorscale='Viridis',
            showscale=True,
            colorbar=dict(title="Shares (M)")
        ),
        text=[f"{s:.1f}M" for s in shares],
        textposition='auto',
        hovertemplate=(
            "<b>%{y}</b><br>" +
            "Shares: %{x:.2f}M<br>" +
            "<extra></extra>"
        )
    ))
    
    fig.update_layout(
        title=f"Top {len(sorted_holders)} Institutional Holders (Latest Disclosure)",
        xaxis_title="Shares Held (Millions)",
        yaxis_title="Institution",
        template=config.CHART_TEMPLATE,
        height=max(450, len(sorted_holders) * 45),
        showlegend=False,
        yaxis=dict(autorange="reversed")
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Summary metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        total_holders = len(holders_data)
        st.metric("Total Institutional Holders", f"{total_holders:,}")
    
    with col2:
        total_shares = sum(h.get('shares', 0) for h in holders_data) / 1e6
        st.metric("Total Shares Held", f"{total_shares:.1f}M")
    
    with col3:
        if sorted_holders:
            largest = sorted_holders[0]
            pct = (largest.get('shares', 0) / sum(h.get('shares', 0) for h in holders_data) * 100) if holders_data else 0
            holder_name = largest.get('holder', 'Unknown')
            display_name = holder_name[:18] + "..." if len(holder_name) > 18 else holder_name
            st.metric("Largest Holder", display_name, f"{pct:.1f}%")


def plot_diversification_concentration_over_time(symbol: str):
    """
    Display diversification and concentration metrics over time using historical holdings data.
    Shows Herfindahl-Hirschman Index (HHI) and Effective N (diversification measure).
    """
    st.subheader("📊 Portfolio Diversification & Concentration Analysis Over Time")
    import plotly.graph_objects as go
    from api_client import fmp_client
    
    # Get disclosure dates
    disclosure_dates = fmp_client.get_fund_disclosure_dates(symbol)
    
    if not disclosure_dates:
        st.info("📊 No historical disclosure data available for diversification analysis")
        return
    
    # Limit to last 8 quarters for performance
    recent_dates = disclosure_dates[:8]
    
    if len(recent_dates) < 2:
        st.info("📊 Insufficient historical data (need at least 2 quarters)")
        return
    
    st.caption(f"Analyzing last {len(recent_dates)} quarters of holdings data")
    
    with st.spinner("Calculating diversification metrics..."):
        metrics_data = []
        
        for date_info in recent_dates:
            year = date_info.get('year')
            quarter = date_info.get('quarter')
            date_str = date_info.get('date', '')
            
            if not year or not quarter:
                continue
            
            # Get holdings for this quarter
            disclosure = fmp_client.get_fund_disclosure(symbol, year, quarter)
            
            if not disclosure:
                continue
            
            # Calculate diversification metrics
            total_value = sum(holding.get('valUsd', 0) for holding in disclosure if holding.get('valUsd', 0) > 0)
            
            if total_value == 0:
                continue
            
            # Calculate weights
            weights = [holding.get('valUsd', 0) / total_value for holding in disclosure if holding.get('valUsd', 0) > 0]
            
            # Herfindahl-Hirschman Index (HHI) - measures concentration
            # HHI = sum of squared weights (0 = perfectly diversified, 1 = concentrated)
            hhi = sum(w ** 2 for w in weights) if weights else 0
            
            # Effective Number of Holdings - inverse of HHI
            # Higher = more diversified
            effective_n = 1 / hhi if hhi > 0 else 0
            
            # Top 10 concentration (% held by top 10)
            sorted_weights = sorted(weights, reverse=True)
            top10_concentration = sum(sorted_weights[:10]) * 100 if len(sorted_weights) >= 10 else sum(sorted_weights) * 100
            
            metrics_data.append({
                'date': date_str,
                'quarter_label': f"Q{quarter} {year}",
                'year': year,
                'quarter': quarter,
                'hhi': hhi,
                'effective_n': effective_n,
                'top10_concentration': top10_concentration,
                'num_holdings': len(weights)
            })
        
        if not metrics_data:
            st.warning("Could not calculate diversification metrics from historical data")
            return
        
        # Sort by date
        metrics_data = sorted(metrics_data, key=lambda x: (x['year'], x['quarter']))
        
        df = pd.DataFrame(metrics_data)
        
        # Create visualizations
        col1, col2 = st.columns(2)
        
        with col1:
            # HHI Over Time (Concentration)
            fig_hhi = go.Figure()
            
            fig_hhi.add_trace(go.Scatter(
                x=df['quarter_label'],
                y=df['hhi'],
                mode='lines+markers',
                name='HHI',
                line=dict(color='#e74c3c', width=3),
                marker=dict(size=8),
                fill='tozeroy',
                fillcolor='rgba(231, 76, 60, 0.2)',
                hovertemplate=(
                    "<b>%{x}</b><br>" +
                    "HHI: %{y:.4f}<br>" +
                    "<extra></extra>"
                )
            ))
            
            fig_hhi.update_layout(
                title="Concentration Index (HHI) Over Time",
                xaxis_title="Quarter",
                yaxis_title="HHI Score",
                template=config.CHART_TEMPLATE,
                height=400,
                showlegend=False
            )
            
            st.plotly_chart(fig_hhi, use_container_width=True)
            st.caption("⬆️ Higher HHI = More concentrated portfolio | ⬇️ Lower HHI = More diversified")
        
        with col2:
            # Effective N Over Time (Diversification)
            fig_eff = go.Figure()
            
            fig_eff.add_trace(go.Scatter(
                x=df['quarter_label'],
                y=df['effective_n'],
                mode='lines+markers',
                name='Effective N',
                line=dict(color='#2ecc71', width=3),
                marker=dict(size=8),
                fill='tozeroy',
                fillcolor='rgba(46, 204, 113, 0.2)',
                hovertemplate=(
                    "<b>%{x}</b><br>" +
                    "Effective N: %{y:.1f}<br>" +
                    "<extra></extra>"
                )
            ))
            
            fig_eff.update_layout(
                title="Effective Number of Holdings Over Time",
                xaxis_title="Quarter",
                yaxis_title="Effective N",
                template=config.CHART_TEMPLATE,
                height=400,
                showlegend=False
            )
            
            st.plotly_chart(fig_eff, use_container_width=True)
            st.caption("⬆️ Higher Effective N = More diversified | ⬇️ Lower = More concentrated")
        
        # Top 10 Concentration Area Chart
        fig_top10 = go.Figure()
        
        fig_top10.add_trace(go.Scatter(
            x=df['quarter_label'],
            y=df['top10_concentration'],
            mode='lines+markers',
            name='Top 10 Concentration',
            line=dict(color='#f39c12', width=3),
            marker=dict(size=8),
            fill='tozeroy',
            fillcolor='rgba(243, 156, 18, 0.3)',
            hovertemplate=(
                "<b>%{x}</b><br>" +
                "Top 10 Holdings: %{y:.1f}%<br>" +
                "<extra></extra>"
            )
        ))
        
        fig_top10.update_layout(
            title="Top 10 Holdings Concentration Over Time",
            xaxis_title="Quarter",
            yaxis_title="% of Portfolio",
            template=config.CHART_TEMPLATE,
            height=400,
            showlegend=False,
            yaxis=dict(range=[0, 100])
        )
        
        st.plotly_chart(fig_top10, use_container_width=True)
        st.caption("Shows what percentage of the portfolio is held by the top 10 positions")
        
        # Summary metrics
        st.divider()
        col1, col2, col3, col4 = st.columns(4)
        
        latest = df.iloc[-1]
        previous = df.iloc[0] if len(df) > 1 else latest
        
        with col1:
            hhi_change = ((latest['hhi'] - previous['hhi']) / previous['hhi'] * 100) if previous['hhi'] > 0 else 0
            st.metric(
                "Current HHI",
                f"{latest['hhi']:.4f}",
                f"{hhi_change:+.1f}%" if len(df) > 1 else None,
                delta_color="inverse"  # Lower is better
            )
        
        with col2:
            eff_change = ((latest['effective_n'] - previous['effective_n']) / previous['effective_n'] * 100) if previous['effective_n'] > 0 else 0
            st.metric(
                "Effective N",
                f"{latest['effective_n']:.0f}",
                f"{eff_change:+.1f}%" if len(df) > 1 else None
            )
        
        with col3:
            top10_change = latest['top10_concentration'] - previous['top10_concentration']
            st.metric(
                "Top 10 Concentration",
                f"{latest['top10_concentration']:.1f}%",
                f"{top10_change:+.1f}%" if len(df) > 1 else None,
                delta_color="inverse"  # Lower is better
            )
        
        with col4:
            holdings_change = latest['num_holdings'] - previous['num_holdings']
            st.metric(
                "Number of Holdings",
                f"{latest['num_holdings']:,}",
                f"{holdings_change:+.0f}" if len(df) > 1 else None
            )
        
        # Info box explaining metrics
        with st.expander("📖 Understanding These Metrics"):
            st.markdown("""
            **Herfindahl-Hirschman Index (HHI):**
            - Measures portfolio concentration (0 to 1 scale)
            - **Lower values** indicate better diversification
            - HHI < 0.01: Highly diversified
            - HHI 0.01-0.15: Moderately diversified
            - HHI > 0.15: Concentrated
            
            **Effective Number of Holdings:**
            - Represents the "true" number of meaningful positions
            - Accounts for position sizes (not just count)
            - **Higher values** = better diversification
            - Example: 100 holdings with one being 90% = Effective N ≈ 1
            
            **Top 10 Concentration:**
            - Percentage of portfolio in the 10 largest positions
            - Shows reliance on top holdings
            - **Lower percentages** = more balanced portfolio
            """)


def plot_sector_performance(sector_data: List[Dict], symbol: str = ""):
    """
    Create a horizontal bar chart showing sector performance for an ETF
    Similar to stock market sector performance displays
    
    Args:
        sector_data: List of dicts with 'sector' and 'weightPercentage' keys
        symbol: ETF symbol for title
    """
    if not sector_data:
        st.info("No sector data available")
        return
    
    df = pd.DataFrame(sector_data)
    
    # Rename columns for consistency
    if 'industry' in df.columns:
        df = df.rename(columns={'industry': 'sector', 'exposure': 'weightPercentage'})
    
    # Sort by weight
    df = df.sort_values('weightPercentage', ascending=True)
    
    # Determine colors (green for positive, but all are positive here, use gradient)
    colors = [config.COLORS['success'] if w > df['weightPercentage'].mean() 
              else config.COLORS['info'] for w in df['weightPercentage']]
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        y=df['sector'],
        x=df['weightPercentage'],
        orientation='h',
        marker=dict(
            color=colors,
            line=dict(color='rgba(255,255,255,0.2)', width=1)
        ),
        text=[f"{w:.2f}%" for w in df['weightPercentage']],
        textposition='outside',
        hovertemplate=(
            "<b>%{y}</b><br>" +
            "Weight: %{x:.2f}%<br>" +
            "<extra></extra>"
        )
    ))
    
    fig.update_layout(
        title=f"Sector Allocation{' - ' + symbol if symbol else ''}",
        xaxis_title="Portfolio Weight (%)",
        yaxis_title="",
        template=config.CHART_TEMPLATE,
        height=max(400, len(df) * 35),
        showlegend=False,
        xaxis=dict(range=[0, max(df['weightPercentage']) * 1.15])
    )
    
    st.plotly_chart(fig, use_container_width=True)


def plot_holdings_leaders_laggers(holdings_data: List[Dict], symbol: str = ""):
    """
    Display holdings by market value and concentration analysis
    Shows portfolio composition differently from weight-based charts
    
    Args:
        holdings_data: List of holdings with their data
        symbol: ETF symbol
    """
    st.subheader(f"📊 {symbol} Holdings Analysis - Market Value & Concentration")
    st.caption("Analysis of holdings by market value and portfolio concentration levels")
    
    if not holdings_data or len(holdings_data) < 5:
        st.info("Insufficient holdings data for analysis")
        return
    
    df = pd.DataFrame(holdings_data)
    
    # Create the chart
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 💰 Top 10 Holdings by Market Value")
        
        # Get top 10 by market value
        top_10_mv = df.nlargest(10, 'marketValue')
        
        # Convert to billions/millions for display
        market_values = []
        labels = []
        for _, row in top_10_mv.iterrows():
            mv = row['marketValue']
            if mv >= 1e9:
                market_values.append(mv / 1e9)
                labels.append('B')
            else:
                market_values.append(mv / 1e6)
                labels.append('M')
        
        fig_mv = go.Figure()
        
        # Create color gradient based on value
        colors = ['#27ae60' if mv == max(market_values) else '#2ecc71' if mv > sum(market_values)/len(market_values) else '#52be80' for mv in market_values]
        
        fig_mv.add_trace(go.Bar(
            y=top_10_mv['name'].apply(lambda x: x[:25] + '...' if len(x) > 25 else x),
            x=market_values,
            orientation='h',
            marker=dict(
                color=colors,
                line=dict(color='rgba(255,255,255,0.2)', width=1)
            ),
            text=[f"${v:.2f}{l}" for v, l in zip(market_values, labels)],
            textposition='outside',
            hovertemplate=(
                "<b>%{y}</b><br>" +
                "Market Value: $%{x:.2f}B<br>" +
                "<extra></extra>"
            )
        ))
        
        fig_mv.update_layout(
            xaxis_title="Market Value ($B / $M)",
            template=config.CHART_TEMPLATE,
            height=450,
            showlegend=False,
            yaxis=dict(autorange="reversed")
        )
        
        st.plotly_chart(fig_mv, use_container_width=True)
        st.caption("💡 Shows absolute dollar value invested in each holding")
    
    with col2:
        st.markdown("### 📊 Portfolio Concentration Analysis")
        
        # Create concentration tiers
        top_5_weight = df.nlargest(5, 'weightPercentage')['weightPercentage'].sum()
        top_6_10_weight = df.nlargest(10, 'weightPercentage')['weightPercentage'].sum() - top_5_weight
        top_11_25_weight = df.nlargest(25, 'weightPercentage')['weightPercentage'].sum() - top_5_weight - top_6_10_weight if len(df) >= 25 else 0
        remaining_weight = 100 - top_5_weight - top_6_10_weight - top_11_25_weight
        
        fig_concentration = go.Figure()
        
        categories = ['Top 5', 'Top 6-10', 'Top 11-25', 'Others']
        values = [top_5_weight, top_6_10_weight, top_11_25_weight, remaining_weight]
        colors_pie = ['#e74c3c', '#f39c12', '#3498db', '#2ecc71']
        
        # Filter out zero values
        filtered_data = [(cat, val, col) for cat, val, col in zip(categories, values, colors_pie) if val > 0]
        if filtered_data:
            categories, values, colors_pie = zip(*filtered_data)
        
        fig_concentration.add_trace(go.Pie(
            labels=categories,
            values=values,
            marker=dict(colors=colors_pie),
            hole=0.4,
            textinfo='label+percent',
            textposition='outside',
            hovertemplate=(
                "<b>%{label}</b><br>" +
                "%{value:.1f}%<br>" +
                "<extra></extra>"
            )
        ))
        
        fig_concentration.update_layout(
            title="Weight Distribution by Tier",
            template=config.CHART_TEMPLATE,
            height=450,
            showlegend=True,
            legend=dict(
                orientation="v",
                yanchor="middle",
                y=0.5,
                xanchor="left",
                x=1.02
            )
        )
        
        st.plotly_chart(fig_concentration, use_container_width=True)
        st.caption("💡 Shows how portfolio weight is distributed across holding tiers")
    
    # Summary metrics below
    st.divider()
    
    col1, col2, col3, col4 = st.columns(4)
    
    total_mv = df['marketValue'].sum()
    avg_mv = df['marketValue'].mean()
    top_holding_weight = df['weightPercentage'].max()
    median_weight = df['weightPercentage'].median()
    
    with col1:
        st.metric(
            "Total Portfolio Value",
            f"${total_mv / 1e9:.2f}B" if total_mv >= 1e9 else f"${total_mv / 1e6:.2f}M"
        )
    
    with col2:
        st.metric(
            "Average Holding Value",
            f"${avg_mv / 1e6:.2f}M"
        )
    
    with col3:
        st.metric(
            "Largest Position",
            f"{top_holding_weight:.2f}%"
        )
    
    with col4:
        st.metric(
            "Median Weight",
            f"{median_weight:.3f}%"
        )





def display_etf_info_dashboard(etf_info: Dict):
    """
    Create a comprehensive visual dashboard using ETF info data
    Displays key metrics, ratios, and information in an accessible format
    
    Args:
        etf_info: Dictionary containing ETF information from API
    """
    import datetime
    st.subheader("📋 Risk Assessment")
    
    if not etf_info:
        st.info("No ETF information available")
        return
    
    # Visual charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Expense ratio comparison (create a gauge-like visualization)
        st.markdown("#### 💰 Expense Ratio Analysis")
        
        exp_ratio = etf_info.get('expenseRatio', 0)
        
        # Create a simple bar showing expense ratio level
        if exp_ratio < 0.10:
            level = "Very Low"
            color = '#2ecc71'
        elif exp_ratio < 0.25:
            level = "Low"
            color = '#3498db'
        elif exp_ratio < 0.50:
            level = "Moderate"
            color = '#f39c12'
        else:
            level = "High"
            color = '#e74c3c'
        
        fig_exp = go.Figure()
        
        fig_exp.add_trace(go.Indicator(
            mode="gauge+number+delta",
            value=exp_ratio,
            title={'text': f"Expense Ratio: {level}"},
            delta={'reference': 0.20},  # Average ETF expense ratio
            gauge={
                'axis': {'range': [0, 1], 'tickformat': '.2f%'},
                'bar': {'color': color},
                'steps': [
                    {'range': [0, 0.10], 'color': 'rgba(46, 204, 113, 0.3)'},
                    {'range': [0.10, 0.25], 'color': 'rgba(52, 152, 219, 0.3)'},
                    {'range': [0.25, 0.50], 'color': 'rgba(243, 156, 18, 0.3)'},
                    {'range': [0.50, 1.0], 'color': 'rgba(231, 76, 60, 0.3)'}
                ],
                'threshold': {
                    'line': {'color': "white", 'width': 4},
                    'thickness': 0.75,
                    'value': 0.20
                }
            }
        ))
        
        fig_exp.update_layout(
            template=config.CHART_TEMPLATE,
            height=300
        )
        
        st.plotly_chart(fig_exp, use_container_width=True)
        st.caption("📍 Compared to average ETF expense ratio of 0.20%")
    
    with col2:
        # Holdings count visualization
        st.markdown("#### 🏢 Portfolio Diversification Level")
        
        holdings = etf_info.get('holdingsCount', 0)
        
        if holdings < 50:
            level = "Concentrated"
            color = '#e74c3c'
            desc = "Focused portfolio with select holdings"
        elif holdings < 200:
            level = "Moderate"
            color = '#f39c12'
            desc = "Balanced diversification"
        elif holdings < 500:
            level = "Diversified"
            color = '#3498db'
            desc = "Well-diversified portfolio"
        else:
            level = "Highly Diversified"
            color = '#2ecc71'
            desc = "Extensive market coverage"
        
        fig_holdings = go.Figure()
        
        fig_holdings.add_trace(go.Indicator(
            mode="number+delta+gauge",
            value=holdings,
            title={'text': f"{level} Portfolio"},
            delta={'reference': 200},  # Average holdings
            gauge={
                'axis': {'range': [0, 1000]},
                'bar': {'color': color},
                'steps': [
                    {'range': [0, 50], 'color': 'rgba(231, 76, 60, 0.3)'},
                    {'range': [50, 200], 'color': 'rgba(243, 156, 18, 0.3)'},
                    {'range': [200, 500], 'color': 'rgba(52, 152, 219, 0.3)'},
                    {'range': [500, 1000], 'color': 'rgba(46, 204, 113, 0.3)'}
                ]
            }
        ))
        
        fig_holdings.update_layout(
            template=config.CHART_TEMPLATE,
            height=300
        )
        
        st.plotly_chart(fig_holdings, use_container_width=True)
        st.caption(f"📊 {desc}")
    
    # Generate investment insight text
    exp_ratio = etf_info.get('expenseRatio', 0)
    holdings = etf_info.get('holdingsCount', 0)
    
    # Expense ratio level
    if exp_ratio < 0.10:
        exp_level = "very low"
    elif exp_ratio < 0.25:
        exp_level = "low"
    elif exp_ratio < 0.50:
        exp_level = "moderate"
    else:
        exp_level = "high"
    
    # Diversification level
    if holdings < 50:
        div_level = "concentrated"
        div_desc = "focused"
    elif holdings < 200:
        div_level = "moderate"
        div_desc = "balanced"
    elif holdings < 500:
        div_level = "diversified"
        div_desc = "well-diversified"
    else:
        div_level = "highly diversified"
        div_desc = "extensively diversified"
    
    # Investment Insight Box
    st.info(f"""
    💡 **Investment Insight**
    
    This ETF offers a **{exp_level} expense ratio** ({exp_ratio:.3f}%) with a **{div_desc} portfolio** ({holdings:,} holdings). 
    
    Lower expense ratios mean lower costs for investors, which can significantly impact long-term returns. 
    {'A highly diversified portfolio helps reduce single-stock risk and provides broader market exposure.' if div_level == 'highly diversified' else 'A concentrated portfolio may offer higher potential returns but comes with increased risk. Consider your risk tolerance when investing.' if div_level == 'concentrated' else 'This balanced approach provides reasonable diversification while maintaining focused exposure to key holdings.'}
    """)
    
    st.divider()

def display_news_section(symbol: str = None, show_general: bool = True):
    """
    Display news and research articles using Tavily API
    
    Args:
        symbol: Optional ETF symbol for specific news, or None for general market news
        show_general: If True, show General Market News option; if False, hide it
    """
    from news_service import news_service
    
    if not config.ENABLE_NEWS or not config.TAVILY_API_KEY:
        st.info("📰 News feature is not enabled. Please add TAVILY_API_KEY to your environment.")
        return
    
    # Dynamic title based on context
    if show_general:
        st.subheader("📰 Market News & Research")
    elif symbol:
        st.subheader(f"📰 {symbol} News & Research")
    else:
        st.subheader("📰 Market News & Research")
    
    # Tab selection for news type with unique key
    news_key = f"news_type_{symbol if symbol else 'market'}"
    
    # Different options based on context
    if show_general:
        # Market Overview tab - only general news
        news_type = "General Market News"
    elif symbol:
        # ETF-specific tab - specific news and research only
        news_type = st.radio(
            "Select News Type",
            ["ETF-Specific News", "Research & Analysis"],
            horizontal=True,
            key=news_key
        )
    else:
        news_type = "General Market News"
    
    if news_type == "ETF-Specific News" and symbol:
        with st.spinner(f"Fetching latest news for {symbol}..."):
            articles = news_service.search_etf_news(symbol, max_results=10)
        
        if articles:
            st.caption(f"📅 Latest news for {symbol} (Last 7 days)")
            
            for i, article in enumerate(articles, 1):
                title = article.get('title', 'Untitled')
                content = article.get('content', 'No content available')
                url = article.get('url', '#')
                score = article.get('score', 0)
                
                with st.expander(f"📄 {title[:80]}..." if len(title) > 80 else f"📄 {title}", expanded=(i <= 2)):
                    # Clean and format content
                    clean_content = content.replace('DIAQQQJ', '').replace('\\', '').strip()
                    # Remove excessive line breaks
                    clean_content = ' '.join(clean_content.split())
                    
                    col1, col2 = st.columns([4, 1])
                    
                    with col1:
                        st.write(clean_content[:350] + "..." if len(clean_content) > 350 else clean_content)
                    
                    with col2:
                        st.markdown(f"**Relevance:** {score:.2f}")
                        st.markdown(f"[Read Full Article]({url})")
        else:
            st.info(f"No recent news found for {symbol}")
    
    elif news_type == "General Market News":
        with st.spinner("Fetching general ETF market news..."):
            articles = news_service.get_market_news(max_results=12)
        
        if articles:
            st.caption("📅 Latest ETF market news (Last 7 days)")
            
            # Display in 2-column grid with proper sizing
            for i in range(0, len(articles), 2):
                col1, col2 = st.columns(2)
                
                with col1:
                    if i < len(articles):
                        article = articles[i]
                        title = article.get('title', 'Untitled')
                        content = article.get('content', '')
                        url = article.get('url', '#')
                        
                        # Truncate long titles
                        display_title = title[:70] + "..." if len(title) > 70 else title
                        
                        st.markdown(f"#### 📰 {display_title}")
                        
                        # Clean content
                        clean_content = content.replace('\\', '').strip()
                        # Remove excessive whitespace
                        clean_content = ' '.join(clean_content.split())
                        
                        # Display shorter excerpt
                        st.write(clean_content[:180] + "..." if len(clean_content) > 180 else clean_content)
                        st.markdown(f"[Read more]({url})")
                        st.markdown("---")
                
                with col2:
                    if i + 1 < len(articles):
                        article = articles[i + 1]
                        title = article.get('title', 'Untitled')
                        content = article.get('content', '')
                        url = article.get('url', '#')
                        
                        # Truncate long titles
                        display_title = title[:70] + "..." if len(title) > 70 else title
                        
                        st.markdown(f"#### 📰 {display_title}")
                        
                        # Clean content
                        clean_content = content.replace('\\', '').strip()
                        # Remove excessive whitespace
                        clean_content = ' '.join(clean_content.split())
                        
                        # Display shorter excerpt
                        st.write(clean_content[:180] + "..." if len(clean_content) > 180 else clean_content)
                        st.markdown(f"[Read more]({url})")
                        st.markdown("---")
        else:
            st.info("No recent market news found")
    
    elif news_type == "Research & Analysis" and symbol:
        with st.spinner(f"Fetching research and analysis for {symbol}..."):
            articles = news_service.search_etf_research(symbol, max_results=10)
        
        if articles:
            st.caption(f"📊 Research & analysis for {symbol} (Last 30 days)")
            
            for article in articles[:8]:  # Limit to 8 articles
                title = article.get('title', 'Untitled')
                content = article.get('content', '')
                url = article.get('url', '#')
                score = article.get('score', 0)
                
                # Truncate title
                display_title = title[:80] + "..." if len(title) > 80 else title
                
                with st.container():
                    st.markdown(f"### 📊 {display_title}")
                    
                    col1, col2 = st.columns([5, 1])
                    
                    with col1:
                        # Clean content
                        clean_content = content.replace('\\', '').strip()
                        clean_content = ' '.join(clean_content.split())
                        st.write(clean_content[:400] + "..." if len(clean_content) > 400 else clean_content)
                    
                    with col2:
                        st.metric("Relevance", f"{score:.2f}")
                        st.markdown(f"[Full Article]({url})")
                    
                    st.divider()
        else:
            st.info(f"No research articles found for {symbol}")
    
    else:
        st.info("Please select an ETF symbol to view specific news and research")


def display_holdings_performance_table(holdings_data: List[Dict], symbol: str = ""):
    """
    Display ETF holdings performance table with price changes and returns
    Similar to stock market leaders table but for holdings within an ETF
    
    Args:
        holdings_data: List of holdings with their data
        symbol: ETF symbol
    """
    st.subheader(f"📊 {symbol} Holdings Market Performance")
    st.caption("Real-time price changes and performance metrics for holdings within this ETF")
    
    if not holdings_data or len(holdings_data) < 5:
        st.info("Insufficient holdings data")
        return
    
    # Get asset symbols from holdings
    df = pd.DataFrame(holdings_data)
    
    if 'asset' not in df.columns:
        st.warning("Asset symbols not available in holdings data")
        return
    
    # Get top 20 holdings by weight
    top_holdings = df.nlargest(20, 'weightPercentage')
    asset_symbols = top_holdings['asset'].tolist()
    
    with st.spinner("Fetching real-time price data for holdings..."):
        # Fetch historical price data for all assets
        performance_data = []
        
        for idx, row in top_holdings.iterrows():
            asset_symbol = row['asset']
            asset_name = row.get('name', asset_symbol)
            weight = row.get('weightPercentage', 0)
            
            try:
                # Get light historical data (EOD)
                price_data = fmp_client.get_historical_price_light(asset_symbol)
                
                if price_data and len(price_data) >= 2:
                    # Sort by date descending
                    price_data_sorted = sorted(price_data, key=lambda x: x['date'], reverse=True)
                    
                    current_price = price_data_sorted[0]['price']
                    previous_price = price_data_sorted[1]['price']
                    
                    # Calculate change
                    price_change = current_price - previous_price
                    percent_change = (price_change / previous_price * 100) if previous_price > 0 else 0
                    
                    performance_data.append({
                        'symbol': asset_symbol,
                        'name': asset_name,
                        'weight': weight,
                        'price': current_price,
                        'change': price_change,
                        'percent_change': percent_change,
                        'volume': price_data_sorted[0].get('volume', 0)
                    })
            except Exception as e:
                continue
        
        if not performance_data:
            st.warning("Could not fetch performance data for holdings")
            return
        
        # Create DataFrame
        perf_df = pd.DataFrame(performance_data)
        
        # Sort by percent change
        perf_df = perf_df.sort_values('percent_change', ascending=False)
        
        # Add rank
        perf_df.insert(0, 'rank', range(1, len(perf_df) + 1))
        
        # Format the display
        display_df = perf_df.copy()
        display_df['weight'] = display_df['weight'].apply(lambda x: f"{x:.2f}%")
        display_df['price'] = display_df['price'].apply(lambda x: f"${x:.2f}")
        display_df['change'] = display_df['change'].apply(lambda x: f"${x:.2f}")
        display_df['percent_change'] = display_df['percent_change'].apply(lambda x: f"{x:+.2f}%")
        display_df['volume'] = display_df['volume'].apply(lambda x: f"{x/1e6:.2f}M" if x > 1e6 else f"{x/1e3:.2f}K")
        
        # Rename columns
        display_df = display_df.rename(columns={
            'rank': 'RANK',
            'symbol': 'SYMBOL',
            'name': 'NAME',
            'weight': 'ETF WEIGHT',
            'price': 'PRICE',
            'change': 'CHANGE',
            'percent_change': 'PERCENT CHANGE',
            'volume': 'VOLUME'
        })
        
        # Display table with custom styling
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "RANK": st.column_config.NumberColumn(width="small"),
                "SYMBOL": st.column_config.TextColumn(width="small"),
                "NAME": st.column_config.TextColumn(width="medium"),
                "ETF WEIGHT": st.column_config.TextColumn(width="small"),
                "PRICE": st.column_config.TextColumn(width="small"),
                "CHANGE": st.column_config.TextColumn(width="small"),
                "PERCENT CHANGE": st.column_config.TextColumn(width="small"),
                "VOLUME": st.column_config.TextColumn(width="small")
            }
        )
        
        # Summary metrics
        st.divider()
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            gainers = len(perf_df[perf_df['percent_change'] > 0])
            st.metric("Gainers", gainers)
        
        with col2:
            losers = len(perf_df[perf_df['percent_change'] < 0])
            st.metric("Losers", losers)
        
        with col3:
            avg_change = perf_df['percent_change'].mean()
            st.metric("Avg Change", f"{avg_change:+.2f}%")
        
        with col4:
            top_performer = perf_df.iloc[0]
            st.metric("Top Performer", top_performer['symbol'], f"{top_performer['percent_change']:+.2f}%")


def plot_leading_etfs_performance(symbols: List[str] = None):
    """
    Display interval-based performance charts for leading ETFs
    Allows selection of time intervals (1min, 5min, 15min, 30min, 1hour, 4hour)
    
    Args:
        symbols: List of ETF symbols to display (defaults to top performers)
    """
    st.subheader("📈 Leading ETFs Performance Chart")
    
    # Time interval selector
    col1, col2 = st.columns([1, 3])
    
    with col1:
        interval = st.selectbox(
            "Time Interval",
            ["1min", "5min", "15min", "30min", "1hour", "4hour"],
            index=2,  # Default to 15min
            key="etf_performance_interval"
        )
    
    with col2:
        st.caption(f"Showing intraday performance at {interval} intervals")
    
    # Default symbols if not provided
    if not symbols:
        symbols = ["SPY", "QQQ", "IWM", "VTI", "DIA"]
    
    # Limit to top 5-10 for performance
    symbols = symbols[:10]
    
    with st.spinner(f"Fetching {interval} interval data for leading ETFs..."):
        chart_data = []
        
        for symbol in symbols:
            try:
                # Get data based on interval
                if interval == "1min":
                    data = fmp_client.get_historical_chart_1min(symbol)
                elif interval == "5min":
                    data = fmp_client.get_historical_chart_5min(symbol)
                elif interval == "15min":
                    data = fmp_client.get_historical_chart_15min(symbol)
                elif interval == "30min":
                    data = fmp_client.get_historical_chart_30min(symbol)
                elif interval == "1hour":
                    data = fmp_client.get_historical_chart_1hour(symbol)
                else:  # 4hour
                    data = fmp_client.get_historical_chart_4hour(symbol)
                
                if data and len(data) > 0:
                    # Sort by date
                    data_sorted = sorted(data, key=lambda x: x['date'])
                    
                    # Calculate percent change from first price
                    first_price = data_sorted[0]['close']
                    
                    for item in data_sorted:
                        percent_change = ((item['close'] - first_price) / first_price * 100) if first_price > 0 else 0
                        chart_data.append({
                            'symbol': symbol,
                            'date': item['date'],
                            'percent_change': percent_change
                        })
            except Exception as e:
                continue
        
        if not chart_data:
            st.warning("Could not fetch performance data")
            return
        
        # Create DataFrame
        df = pd.DataFrame(chart_data)
        
        # Create line chart
        fig = go.Figure()
        
        for symbol in df['symbol'].unique():
            symbol_data = df[df['symbol'] == symbol]
            
            # Determine color based on final performance
            final_change = symbol_data['percent_change'].iloc[-1]
            color = '#2ecc71' if final_change > 0 else '#e74c3c'
            
            fig.add_trace(go.Scatter(
                x=symbol_data['date'],
                y=symbol_data['percent_change'],
                mode='lines',
                name=symbol,
                line=dict(width=2),
                hovertemplate=(
                    f"<b>{symbol}</b><br>" +
                    "Time: %{x}<br>" +
                    "Change: %{y:.2f}%<br>" +
                    "<extra></extra>"
                )
            ))
        
        fig.update_layout(
            title=f"Intraday Performance ({interval} intervals)",
            xaxis_title="Time",
            yaxis_title="Percent Change (%)",
            template=config.CHART_TEMPLATE,
            height=500,
            hovermode='x unified',
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )
        
        # Add zero line
        fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Performance summary table
        st.markdown("### Performance Summary")
        
        summary_data = []
        for symbol in df['symbol'].unique():
            symbol_data = df[df['symbol'] == symbol]
            final_change = symbol_data['percent_change'].iloc[-1]
            
            summary_data.append({
                'Symbol': symbol,
                'Change': f"{final_change:+.2f}%"
            })
        
        # Sort by change
        summary_df = pd.DataFrame(summary_data)
        summary_df['Change_num'] = summary_df['Change'].str.rstrip('%').astype(float)
        summary_df = summary_df.sort_values('Change_num', ascending=False).drop('Change_num', axis=1)
        
        st.dataframe(summary_df, use_container_width=True, hide_index=True)


