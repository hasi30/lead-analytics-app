
import streamlit as st
import pandas as pd
import plotly.express as px
import pycountry

from modules.database import (
    import_leads,
    get_duplicate_report,
    get_all_leads,
    get_dashboard_stats,
    get_monthly_report,
    get_location_report,
    get_upload_history,
    create_database_backup,
    restore_database_backup,
    clear_test_data,
    get_leads_by_type,
    get_daily_analysis,
    get_daily_duplicate_report
)

from modules.data_import import read_uploaded_preview


# --------------------------------------------------
# PROFESSIONAL CHART THEME
# --------------------------------------------------
CHART_COLORS = ["#22d3ee", "#818cf8", "#34d399", "#fbbf24", "#f472b6", "#60a5fa"]


def style_chart(fig, height=360):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(8,22,40,0.18)",
        font=dict(family="Inter, sans-serif", color="#dbeafe", size=12),
        margin=dict(l=18, r=18, t=42, b=18),
        title_font=dict(size=17, color="#f3f7ff"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        hoverlabel=dict(bgcolor="#10243b", bordercolor="#22d3ee", font=dict(color="#f8fbff")),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor="rgba(148,163,184,.18)")
    fig.update_yaxes(showgrid=True, gridcolor="rgba(148,163,184,.13)", zeroline=False)
    return fig


# --------------------------------------------------
# PAGE SETTINGS
# --------------------------------------------------

st.set_page_config(
    page_title="Lead Data Analytics",
    page_icon="📊",
    layout="wide"
)




# --------------------------------------------------
# PREMIUM VIBRANT DARK UI
# --------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');
:root {
  --bg:#07111f; --panel:#0d1b2e; --panel2:#11243b;
  --blue:#3b82f6; --cyan:#22d3ee; --violet:#8b5cf6;
  --pink:#ec4899; --green:#34d399; --amber:#fbbf24;
  --text:#eef5ff; --muted:#9bb0ca;
}
html, body, [class*="css"] {font-family:Inter,sans-serif;}
.stApp {
 background:
 radial-gradient(ellipse at 10% 0%,rgba(59,130,246,.20),transparent 32%),
 radial-gradient(ellipse at 92% 14%,rgba(139,92,246,.16),transparent 30%),
 linear-gradient(145deg,#060e1b,#09182b 58%,#071321);
 color:var(--text);
}
[data-testid="stHeader"] {background:rgba(5,14,27,.78);}
.main .block-container {max-width:1540px;padding-top:.65rem;padding-bottom:3rem;}
h1,h2,h3,h4 {color:#f5f8ff!important;letter-spacing:-.035em;}
h1 {font-weight:900!important;}
p,label,.stMarkdown {color:#c8d7ea;}
[data-testid="stCaptionContainer"] {color:var(--muted)!important;}


/* Full-width page identity banner */
.page-hero{position:relative;isolation:isolate;overflow:hidden;display:flex;align-items:center;justify-content:space-between;min-height:132px;margin:0 0 24px;padding:22px 30px;border-radius:20px;border:1px solid color-mix(in srgb,var(--hero-a) 38%,transparent);background:radial-gradient(ellipse at 8% 0%,color-mix(in srgb,var(--hero-a) 22%,transparent),transparent 45%),radial-gradient(ellipse at 90% 100%,color-mix(in srgb,var(--hero-b) 24%,transparent),transparent 42%),linear-gradient(110deg,rgba(14,34,59,.98),rgba(10,22,43,.96));box-shadow:0 14px 38px rgba(0,0,0,.22),inset 0 1px 0 rgba(255,255,255,.05)}
.page-hero:before{content:"";position:absolute;inset:0;z-index:-1;opacity:.18;background-image:linear-gradient(rgba(148,190,255,.14) 1px,transparent 1px),linear-gradient(90deg,rgba(148,190,255,.14) 1px,transparent 1px);background-size:30px 30px;mask-image:linear-gradient(90deg,black,transparent 85%)}
.hero-content{position:relative;z-index:2}.hero-kicker{font-size:.68rem;font-weight:850;letter-spacing:.16em;color:#a9c1df;display:flex;align-items:center;gap:9px}.hero-live-dot{width:7px;height:7px;border-radius:50%;background:#34d399;box-shadow:0 0 12px #34d399}.hero-kicker-sep{color:#526d91}.hero-title-row{display:flex;align-items:center;gap:15px;margin-top:12px}.hero-icon{width:53px;height:53px;display:grid;place-items:center;border-radius:15px;font-size:1.8rem;background:linear-gradient(140deg,color-mix(in srgb,var(--hero-a) 25%,#142a47),color-mix(in srgb,var(--hero-b) 28%,#14213a));border:1px solid color-mix(in srgb,var(--hero-a) 48%,transparent);box-shadow:0 0 25px color-mix(in srgb,var(--hero-a) 18%,transparent)}.hero-title{font-size:clamp(1.2rem,2.2vw,1.8rem);line-height:1.15;font-weight:900;letter-spacing:-.04em;color:#f5f9ff}.hero-subtitle{margin-top:5px;font-size:.86rem;color:#a9bfd9}.hero-visual{position:absolute;right:7%;top:50%;width:205px;height:120px;transform:translateY(-50%);opacity:.9}.hero-ring{position:absolute;border:1px solid color-mix(in srgb,var(--hero-a) 38%,transparent);border-radius:50%;transform:rotate(-22deg)}.ring-one{width:170px;height:75px;right:4px;top:18px}.ring-two{width:125px;height:105px;right:26px;top:2px;border-color:color-mix(in srgb,var(--hero-b) 48%,transparent)}.hero-bars{position:absolute;right:34px;bottom:17px;height:65px;display:flex;align-items:end;gap:7px}.hero-bars i{display:block;width:9px;border-radius:6px 6px 2px 2px;background:linear-gradient(180deg,var(--hero-a),var(--hero-b));box-shadow:0 0 13px color-mix(in srgb,var(--hero-a) 32%,transparent)}.hero-bars i:nth-child(1){height:25%}.hero-bars i:nth-child(2){height:48%}.hero-bars i:nth-child(3){height:36%}.hero-bars i:nth-child(4){height:76%}.hero-bars i:nth-child(5){height:55%}.hero-bars i:nth-child(6){height:95%}.hero-bars i:nth-child(7){height:68%}.hero-spark{position:absolute;right:9px;top:2px;color:var(--hero-a);font-size:1.5rem;text-shadow:0 0 18px var(--hero-a)}.hero-orb{position:absolute;border-radius:50%;filter:blur(20px);opacity:.2;z-index:-1}.hero-orb-one{width:100px;height:100px;background:var(--hero-a);right:18%;top:-55px}.hero-orb-two{width:110px;height:110px;background:var(--hero-b);right:-35px;bottom:-65px}.hero-bottom-line{position:absolute;bottom:0;left:30px;width:90px;height:3px;border-radius:4px;background:linear-gradient(90deg,var(--hero-a),var(--hero-b))}
@media(max-width:700px){.page-hero{min-height:115px;padding:18px}.hero-visual{right:-65px;opacity:.28}.hero-title{font-size:1.15rem}.hero-subtitle{font-size:.75rem}}

/* Premium chart styling */
[data-testid="stPlotlyChart"] {background:linear-gradient(145deg,rgba(14,34,58,.62),rgba(8,22,40,.72));border:1px solid rgba(91,157,225,.22);border-radius:18px;padding:10px;box-shadow:0 12px 30px rgba(0,0,0,.16);transition:all .22s ease}
[data-testid="stPlotlyChart"]:hover {border-color:rgba(34,211,238,.72);box-shadow:0 0 0 1px rgba(34,211,238,.18),0 16px 36px rgba(34,211,238,.10);transform:translateY(-2px)}

/* Sidebar shell */
section[data-testid="stSidebar"] {
 background:linear-gradient(180deg,#0b1d34 0%,#081426 72%,#0a1830 100%);
 border-right:1px solid rgba(111,166,255,.22);
}
section[data-testid="stSidebar"] > div {background:transparent;}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {color:#a9bfdc;}
section[data-testid="stSidebar"] .stButton {margin:0 0 7px 0;}
section[data-testid="stSidebar"] .stButton > button {
 width:100%; min-height:46px; text-align:left;
 justify-content:flex-start; padding: .68rem .9rem;
 color:#dceaff!important; font-weight:650; font-size:.91rem;
 background:linear-gradient(110deg,rgba(22,43,70,.92),rgba(13,30,51,.94));
 border:1px solid rgba(130,169,218,.16); border-radius:12px;
 box-shadow:0 5px 15px rgba(0,0,0,.13);
 transition:all .18s ease;
}
section[data-testid="stSidebar"] .stButton > button:hover {
 color:white!important; border-color:rgba(56,189,248,.65);
 background:linear-gradient(105deg,rgba(37,99,235,.35),rgba(124,58,237,.25));
 transform:translateX(3px);
}
section[data-testid="stSidebar"] [data-testid="stButton"]:has(button[kind="primary"]) > button,
section[data-testid="stSidebar"] button[kind="primary"] {
 color:#fff!important; border:1px solid rgba(96,165,250,.75)!important;
 background:linear-gradient(105deg,#2563eb,#4f46e5 58%,#7c3aed)!important;
 box-shadow:0 8px 22px rgba(37,99,235,.28);
}
section[data-testid="stSidebar"] [data-testid="stButton"] button:focus {box-shadow:0 0 0 2px rgba(34,211,238,.28);}

/* Hero / cards */
[data-testid="stMetric"] {
 position:relative; overflow:hidden; isolation:isolate;
 background:
   radial-gradient(circle at 100% 0%,rgba(34,211,238,.15),transparent 42%),
   linear-gradient(145deg,rgba(20,43,74,.99),rgba(9,25,45,.99));
 border:1px solid rgba(96,165,250,.30); border-radius:18px;
 padding:19px 20px; min-height:112px;
 box-shadow:0 12px 28px rgba(0,0,0,.22), inset 0 1px 0 rgba(255,255,255,.035);
 transition:transform .22s ease,border-color .22s ease,box-shadow .22s ease;
 cursor:default;
}
[data-testid="stMetric"]::before {
 content:""; position:absolute; z-index:-1; left:0; top:0; bottom:0; width:4px;
 background:linear-gradient(180deg,#22d3ee,#3b82f6,#8b5cf6,#ec4899);
 opacity:.95;
}
[data-testid="stMetric"]::after {
 content:""; position:absolute; pointer-events:none; inset:0; border-radius:inherit;
 background:linear-gradient(115deg,transparent 25%,rgba(255,255,255,.055) 48%,transparent 68%);
 transform:translateX(-115%); transition:transform .55s ease;
}
[data-testid="stMetric"]:hover {
 transform:translateY(-5px) scale(1.012);
 border-color:rgba(34,211,238,.95);
 outline:1px solid rgba(59,130,246,.48); outline-offset:3px;
 box-shadow:0 0 0 4px rgba(34,211,238,.10),0 16px 38px rgba(34,130,246,.24),0 0 24px rgba(139,92,246,.18);
}
[data-testid="stMetric"]:hover::after {transform:translateX(115%);}
[data-testid="stMetricLabel"] p {color:#b7cce6!important;font-weight:700;letter-spacing:.015em;}
[data-testid="stMetricValue"] {color:#f7fbff!important;font-weight:900;letter-spacing:-.035em;text-shadow:0 0 18px rgba(34,211,238,.12);}
[data-testid="stMetricDelta"] {font-weight:750;}
/* Chart panels get the same neon edge on hover */
[data-testid="stElementContainer"]:has([data-testid="stVegaLiteChart"]),
[data-testid="stElementContainer"]:has([data-testid="stArrowVegaLiteChart"]),
[data-testid="stElementContainer"]:has([data-testid="stPlotlyChart"]) {
 border:1px solid rgba(96,165,250,.22);border-radius:16px;padding:8px;
 background:rgba(11,27,47,.42);transition:border-color .2s ease,box-shadow .2s ease;
}
[data-testid="stElementContainer"]:has([data-testid="stVegaLiteChart"]):hover,
[data-testid="stElementContainer"]:has([data-testid="stArrowVegaLiteChart"]):hover,
[data-testid="stElementContainer"]:has([data-testid="stPlotlyChart"]):hover {
 border-color:rgba(34,211,238,.75);box-shadow:0 0 0 3px rgba(34,211,238,.09),0 10px 28px rgba(37,99,235,.14);
}
.stButton > button,.stDownloadButton > button,[data-testid="stFormSubmitButton"] > button {
 color:white!important; background:linear-gradient(110deg,#2563eb,#0891b2);
 border:0;border-radius:10px;font-weight:750;box-shadow:0 6px 18px rgba(37,99,235,.20);
}
.stButton > button:hover,.stDownloadButton > button:hover {filter:brightness(1.14);transform:translateY(-1px);}
.stTextInput input,.stNumberInput input,.stDateInput input,.stTextArea textarea,
[data-baseweb="select"]>div {
 background:#0d1e32!important;color:#f0f6ff!important;
 border:1px solid rgba(132,166,210,.25)!important;border-radius:10px!important;
}
[data-testid="stDataFrame"],[data-testid="stTable"] {border:1px solid rgba(132,166,210,.2);border-radius:13px;overflow:hidden;}
[data-testid="stFileUploader"] section {
 background:rgba(14,31,52,.82);border:1px dashed rgba(34,211,238,.55);border-radius:15px;
}
[data-testid="stExpander"] {background:rgba(13,27,45,.72);border:1px solid rgba(132,166,210,.18);border-radius:13px;}
[data-testid="stTabs"] button {color:#a9bfd7;font-weight:650;}
[data-testid="stTabs"] button[aria-selected="true"] {color:#67e8f9!important;border-bottom-color:#22d3ee!important;}
hr {border-color:rgba(132,166,210,.17)!important;}
footer {visibility:hidden;}
@media(max-width:800px){.main .block-container{padding:1rem .8rem 2rem;}}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# BUTTON-BASED SIDEBAR NAVIGATION
# --------------------------------------------------

PAGES = [
    ("📊", "Dashboard"),
    ("📚", "Master History"),
    ("📤", "Daily Uploads"),
    ("📈", "Daily Analysis"),
    ("🔍", "Daily Duplicates"),
    ("🗃️", "Lead Database"),
    ("🧠", "Duplicate Intelligence"),
    ("📁", "Import History"),
    ("💾", "Backup & Restore"),
    ("🧹", "Clear Test Data"),
]
PAGE_LABELS = {f"{icon} {name}": f"{icon} {name}" for icon, name in PAGES}

if "main_navigation" not in st.session_state:
    st.session_state.main_navigation = "📊 Dashboard"

with st.sidebar:
    st.markdown(
        """
        <div style="padding:12px 8px 18px 8px;">
          <div style="font-size:1.28rem;font-weight:900;letter-spacing:-.04em;color:#f7fbff;">
            <span style="color:#60a5fa;">✦</span> LEAD ANALYTICS
          </div>
          <div style="font-size:.75rem;color:#91aaca;letter-spacing:.12em;margin-top:5px;">
            DATA GROWTH WORKSPACE
          </div>
          <div style="height:3px;width:58px;border-radius:5px;margin-top:13px;
                      background:linear-gradient(90deg,#22d3ee,#3b82f6,#8b5cf6);"></div>
        </div>
        """,
        unsafe_allow_html=True
    )
    st.caption("WORKSPACE MENU")
    for icon, name in PAGES:
        label = f"{icon} {name}"
        is_active = st.session_state.main_navigation == label
        if st.button(
            label,
            key=f"nav_btn_{name.lower().replace(' ', '_').replace('&', 'and')}",
            type="primary" if is_active else "secondary",
            use_container_width=True
        ):
            st.session_state.main_navigation = label
            st.rerun()
    st.markdown(
        """
        <div style="margin-top:22px;padding:12px;border-radius:12px;
                    background:linear-gradient(120deg,rgba(37,99,235,.16),rgba(139,92,246,.13));
                    border:1px solid rgba(96,165,250,.2);">
          <div style="font-size:.7rem;font-weight:800;letter-spacing:.1em;color:#67e8f9;">LEAD INSIGHTS</div>
          <div style="font-size:.78rem;color:#b5c8e1;margin-top:5px;">Track • Compare • Grow</div>
        </div>
        """,
        unsafe_allow_html=True
    )

page = st.session_state.main_navigation

# --------------------------------------------------
# DYNAMIC PAGE HERO BANNER
# --------------------------------------------------
PAGE_META = {
    "📊 Dashboard": ("DASHBOARD OVERVIEW", "Your lead performance at a glance", "📊", "#22d3ee", "#6366f1"),
    "📚 Master History": ("MASTER HISTORY", "Explore your complete lead records", "📚", "#38bdf8", "#8b5cf6"),
    "📤 Daily Uploads": ("DAILY UPLOAD CENTER", "Bring your latest lead files into one workspace", "📤", "#34d399", "#0891b2"),
    "📈 Daily Analysis": ("DAILY ANALYSIS", "Compare today's leads and discover new opportunities", "📈", "#fbbf24", "#ec4899"),
    "🔍 Daily Duplicates": ("DAILY DUPLICATES", "Find repeated contacts across daily uploads", "🔍", "#22d3ee", "#8b5cf6"),
    "🗃️ Lead Database": ("LEAD DATABASE", "Search, review and manage your lead records", "🗃️", "#60a5fa", "#06b6d4"),
    "🧠 Duplicate Intelligence": ("DUPLICATE INTELLIGENCE", "Understand contact overlap and repeat patterns", "🧠", "#c084fc", "#ec4899"),
    "📁 Import History": ("IMPORT HISTORY", "Review your previous data imports", "📁", "#38bdf8", "#6366f1"),
    "💾 Backup & Restore": ("BACKUP & RESTORE", "Protect and restore your lead database", "💾", "#34d399", "#3b82f6"),
    "🧹 Clear Test Data": ("CLEAR TEST DATA", "Manage temporary testing records", "🧹", "#fbbf24", "#f97316"),
}
hero_title, hero_subtitle, hero_icon, hero_c1, hero_c2 = PAGE_META.get(
    page, ("LEAD ANALYTICS WORKSPACE", "Turn lead data into clear decisions", "✦", "#22d3ee", "#8b5cf6")
)
st.markdown(f"""
<div class="page-hero" style="--hero-a:{hero_c1};--hero-b:{hero_c2};">
  <div class="hero-orb hero-orb-one"></div><div class="hero-orb hero-orb-two"></div>
  <div class="hero-content">
    <div class="hero-kicker"><span class="hero-live-dot"></span> LEAD ANALYTICS <span class="hero-kicker-sep">/</span> DATA GROWTH WORKSPACE</div>
    <div class="hero-title-row"><div class="hero-icon">{hero_icon}</div><div><div class="hero-title">{hero_title}</div><div class="hero-subtitle">{hero_subtitle}</div></div></div>
  </div>
  <div class="hero-visual" aria-hidden="true"><div class="hero-ring ring-one"></div><div class="hero-ring ring-two"></div><div class="hero-bars"><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div><div class="hero-spark">✦</div></div>
  <div class="hero-bottom-line"></div>
</div>
""", unsafe_allow_html=True)


if page == "📊 Dashboard":
    # --------------------------------------------------
    # DASHBOARD OVERVIEW
    # --------------------------------------------------

    st.header("📊 Dashboard Overview")

    stats = get_dashboard_stats()

    col1, col2, col3 = st.columns(3)

    col1.metric("👥 Total Leads", stats["total"])
    col2.metric("⚡ Today's Leads", stats["today"])
    col3.metric("📅 This Month Leads", stats["month"])

    col4, col5, col6 = st.columns(3)

    col4.metric("🎯 Unique Contact Numbers", stats["unique"])
    col5.metric("🔵 Facebook Leads", stats["facebook"])
    col6.metric("🟣 Instagram Leads", stats["instagram"])


    st.divider()

    # --------------------------------------------------
    # MONTHLY LEADS REPORT
    # --------------------------------------------------

    st.header("📅 Monthly Leads Report")

    monthly_data = get_monthly_report()

    if not monthly_data.empty:

        st.subheader("All Months Overview")

        st.dataframe(
            monthly_data,
            width="stretch",
            hide_index=True
        )

        st.subheader("Filter Monthly Report")

        month_options = ["All Months"] + sorted(
            monthly_data["month_year"].unique().tolist(),
            reverse=True
        )

        selected_month = st.selectbox(
            "Select Month",
            month_options
        )

        if selected_month == "All Months":
            filtered_monthly = monthly_data.copy()
        else:
            filtered_monthly = monthly_data[
                monthly_data["month_year"] == selected_month
            ]

        st.write(f"Selected Report: {selected_month}")

        st.dataframe(
            filtered_monthly,
            width="stretch",
            hide_index=True
        )

        st.subheader("Monthly Lead Performance")
        monthly_fig = px.bar(
            filtered_monthly, x="month_year", y="total_leads",
            color_discrete_sequence=["#22d3ee"],
            labels={"month_year": "Month", "total_leads": "Leads"},
            title="Lead volume by month", text_auto=True,
        )
        monthly_fig.update_traces(marker_line_color="#a5f3fc", marker_line_width=0.6,
                                  marker_cornerradius=7, hovertemplate="%{x}<br><b>%{y:,}</b> leads<extra></extra>")
        style_chart(monthly_fig, 370)
        st.plotly_chart(monthly_fig, use_container_width=True, config={"displayModeBar": False})

        st.subheader("Facebook vs Instagram")
        platform_fig = px.bar(
            filtered_monthly, x="month_year", y=["facebook_leads", "instagram_leads"],
            barmode="group", color_discrete_sequence=["#60a5fa", "#c084fc"],
            labels={"month_year": "Month", "value": "Leads", "variable": "Platform"},
            title="Platform performance comparison",
        )
        platform_fig.update_traces(marker_line_width=0, hovertemplate="%{fullData.name}<br>%{x}<br><b>%{y:,}</b> leads<extra></extra>")
        style_chart(platform_fig, 370)
        # Move platform legend to the right side of the chart
        platform_fig.update_layout(
            legend=dict(
                orientation="v", yanchor="middle", y=0.5,
                xanchor="left", x=1.02,
                bgcolor="rgba(0,0,0,0)",
                font=dict(color="#dbeafe", size=12),
            ),
            margin=dict(l=18, r=155, t=55, b=35),
            title=dict(text="Platform performance comparison", x=0.02, xanchor="left"),
        )
        st.plotly_chart(platform_fig, use_container_width=True, config={"displayModeBar": False})

        st.download_button(
            "📥 Download Selected Monthly Report CSV",
            data=filtered_monthly.to_csv(index=False).encode("utf-8-sig"),
            file_name="monthly_leads_report.csv",
            mime="text/csv"
        )

    else:
        st.info("No monthly report data available.")


    st.divider()

    # --------------------------------------------------
    # COUNTRY-WISE LEAD ANALYSIS
    # --------------------------------------------------

    st.header("🌍 Country-wise Lead Analysis")

    country_report, city_report = get_location_report()

    # Keep genuine country names only; discard email IDs, blanks and invalid labels.
    if not country_report.empty and {"Country", "Total_Leads"}.issubset(country_report.columns):
        country_aliases = {
            "usa": "United States",
            "us": "United States",
            "uk": "United Kingdom",
            "uae": "United Arab Emirates",
            "south korea": "Korea, Republic of",
            "north korea": "Korea, Democratic People's Republic of",
        }

        def clean_country_name(value):
            raw = str(value).strip()
            if not raw or "@" in raw or any(ch.isdigit() for ch in raw):
                return None
            alias = country_aliases.get(raw.casefold())
            if alias:
                return alias
            try:
                return pycountry.countries.lookup(raw).name
            except LookupError:
                return None

        country_report = country_report.copy()
        country_report["Country"] = country_report["Country"].apply(clean_country_name)
        country_report = country_report.dropna(subset=["Country"])
        if not country_report.empty:
            country_report["Total_Leads"] = pd.to_numeric(country_report["Total_Leads"], errors="coerce").fillna(0)
            country_report = country_report.groupby("Country", as_index=False)["Total_Leads"].sum()
            country_report = country_report.sort_values("Total_Leads", ascending=False)

    if not country_report.empty:

        st.subheader("Country-wise Leads")

        st.dataframe(
            country_report,
            width="stretch",
            hide_index=True
        )

        country_plot = country_report.sort_values("Total_Leads", ascending=True).tail(15)
        country_fig = px.bar(
            country_plot, x="Total_Leads", y="Country", orientation="h",
            color="Total_Leads", color_continuous_scale=["#164e63", "#0ea5e9", "#818cf8", "#c084fc"],
            labels={"Total_Leads": "Leads", "Country": "Country"},
            title="Top countries by lead volume", text_auto=True,
        )
        country_fig.update_layout(coloraxis_showscale=False)
        country_fig.update_traces(marker_line_width=0, hovertemplate="%{y}<br><b>%{x:,}</b> leads<extra></extra>")
        style_chart(country_fig, max(360, 30 * len(country_plot) + 100))
        st.plotly_chart(country_fig, use_container_width=True, config={"displayModeBar": False})

        st.download_button(
            "📥 Download Country Report CSV",
            data=country_report.to_csv(index=False).encode("utf-8-sig"),
            file_name="country_leads_report.csv",
            mime="text/csv"
        )

    else:
        st.info("No country data available.")


    st.divider()


if page == "📤 Daily Uploads":
    # --------------------------------------------------
    # MULTI-FILE DAILY UPLOAD CENTER
    # --------------------------------------------------

    st.header("📦 Daily Upload Center")
    st.caption(
        "Select multiple ZIP, CSV or Excel files together. "
        "All valid records will be imported as Daily Uploads."
    )

    uploaded_files = st.file_uploader(
        "Select multiple ZIP, CSV or Excel files",
        type=["zip", "csv", "xlsx", "xls"],
        accept_multiple_files=True,
        help=(
            "You can select several files at once. ZIP files may contain "
            "multiple CSV/Excel files."
        ),
        key="daily_multi_file_uploader"
    )

    if uploaded_files:
        prepared_uploads = []
        preview_frames = []
        all_errors = []

        with st.spinner("Reading selected files..."):
            for upload_index, uploaded_file in enumerate(uploaded_files):
                try:
                    file_data, file_errors = read_uploaded_preview(uploaded_file)
                    all_errors.extend(
                        [f"{uploaded_file.name}: {message}" for message in file_errors]
                    )

                    if file_data is not None and not file_data.empty:
                        file_data = file_data.copy()
                        # Internal marker keeps each uploaded file separate during import.
                        file_data["__daily_upload_index"] = upload_index
                        preview_frames.append(file_data)
                        prepared_uploads.append({
                            "index": upload_index,
                            "file": uploaded_file,
                            "data": file_data
                        })
                    else:
                        all_errors.append(
                            f"{uploaded_file.name}: No lead records were found."
                        )
                except Exception as exc:
                    all_errors.append(f"{uploaded_file.name}: Could not read file - {exc}")

        if preview_frames:
            combined_data = pd.concat(preview_frames, ignore_index=True, sort=False)

            if "Normalized Contact Number" in combined_data.columns:
                importable_mask = (
                    combined_data["Normalized Contact Number"]
                    .fillna("").astype(str).str.strip().ne("")
                )
            else:
                importable_mask = (
                    combined_data["Contact Number"]
                    .fillna("").astype(str).str.strip().ne("")
                )

            importable_data = combined_data.loc[importable_mask].copy()
            review_data = combined_data.loc[~importable_mask].copy()

            warning_count = (
                combined_data["Validation Status"].eq("Warning").sum()
                if "Validation Status" in combined_data.columns else 0
            )

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Files Selected", len(uploaded_files))
            col2.metric("Files Read", len(prepared_uploads))
            col3.metric("Total Records", len(combined_data))
            col4.metric("Ready to Import", len(importable_data))

            st.subheader("File-wise Record Count")
            file_counts = (
                combined_data.groupby(["__daily_upload_index", "Source File"], dropna=False)
                .size().reset_index(name="Records")
            )
            st.dataframe(
                file_counts[["Source File", "Records"]],
                width="stretch",
                hide_index=True
            )

            st.subheader("Combined Lead Data Preview")
            st.dataframe(
                combined_data.drop(columns=["__daily_upload_index"], errors="ignore"),
                width="stretch",
                hide_index=True
            )

            if warning_count:
                st.warning(
                    f"{warning_count} records have validation warnings. "
                    "Records with valid contact numbers can still be imported."
                )

            if not review_data.empty:
                st.error(
                    f"{len(review_data)} records have a missing or invalid contact number "
                    "and will be skipped."
                )
                review_columns = [
                    column for column in [
                        "Name", "Contact Number", "City", "Country",
                        "Source File", "Source Row", "Validation Issues"
                    ] if column in review_data.columns
                ]
                st.dataframe(
                    review_data[review_columns],
                    width="stretch",
                    hide_index=True
                )

            st.download_button(
                "📥 Download Combined Preview as CSV",
                data=combined_data.drop(
                    columns=["__daily_upload_index"], errors="ignore"
                ).to_csv(index=False).encode("utf-8-sig"),
                file_name="daily_uploads_preview.csv",
                mime="text/csv"
            )

            st.divider()
            st.subheader("Confirm Daily Import")
            st.info(
                f"{len(importable_data)} records from {len(prepared_uploads)} readable "
                f"files are ready. {len(review_data)} invalid/missing phone records "
                "will be skipped. Duplicate contact numbers are preserved; no lead is deleted."
            )

            if st.button(
                "Confirm & Import All Files to Daily Uploads",
                type="primary",
                disabled=(len(importable_data) == 0),
                key="confirm_all_daily_uploads"
            ):
                success_count = 0
                imported_records = 0
                failed_files = []

                progress = st.progress(0)
                status_text = st.empty()

                for position, item in enumerate(prepared_uploads, start=1):
                    one_file_data = item["data"]
                    if "Normalized Contact Number" in one_file_data.columns:
                        one_file_mask = (
                            one_file_data["Normalized Contact Number"]
                            .fillna("").astype(str).str.strip().ne("")
                        )
                    else:
                        one_file_mask = (
                            one_file_data["Contact Number"]
                            .fillna("").astype(str).str.strip().ne("")
                        )

                    one_file_data = one_file_data.loc[one_file_mask].drop(
                        columns=["__daily_upload_index"], errors="ignore"
                    )

                    if one_file_data.empty:
                        status_text.info(
                            f"Skipping {item['file'].name}: no importable phone numbers."
                        )
                    else:
                        try:
                            result = import_leads(
                                one_file_data,
                                item["file"].name,
                                item["file"].getvalue(),
                                import_type="daily"
                            )

                            if result["status"] == "success":
                                success_count += 1
                                imported_records += result["count"]
                            elif result["status"] == "duplicate_file":
                                failed_files.append(
                                    f"{item['file'].name}: already imported (exact same file)"
                                )
                            else:
                                failed_files.append(
                                    f"{item['file'].name}: {result.get('message', 'Import failed')}"
                                )
                        except Exception as exc:
                            failed_files.append(f"{item['file'].name}: {exc}")

                    progress.progress(position / len(prepared_uploads))

                status_text.empty()
                st.success(
                    f"Completed: {success_count} file(s) imported, "
                    f"{imported_records} lead record(s) saved to Daily Uploads."
                )
                if failed_files:
                    st.warning("Some files were not imported:")
                    for failure in failed_files:
                        st.write(f"- {failure}")
                if len(review_data) > 0:
                    st.warning(
                        f"{len(review_data)} records were skipped due to missing or invalid phone numbers."
                    )
                st.rerun()

        else:
            st.warning("No readable lead records were found in the selected files.")

        if all_errors:
            with st.expander("Import Warnings", expanded=False):
                for message in all_errors:
                    st.warning(message)

    else:
        st.info("Select one or more ZIP, CSV or Excel files to begin.")

    st.divider()


if page == "📚 Master History":
    st.header("📚 Master History")
    st.caption("Historical reference dataset. Existing database rows are treated as Master History.")
    master_history = get_leads_by_type("master")
    st.metric("Historical Records", len(master_history))
    if not master_history.empty:
        st.dataframe(master_history, width="stretch", hide_index=True)
        st.download_button("Download Master History CSV", master_history.to_csv(index=False).encode("utf-8-sig"), "master_history.csv", "text/csv")
    else:
        st.info("No Master History records found yet.")
    st.divider()
    st.subheader("Import Historical Master Dataset")
    master_file = st.file_uploader("Upload historical ZIP, CSV or Excel", type=["zip", "csv", "xlsx", "xls"], key="master_history_upload")
    if master_file is not None:
        master_preview, master_errors = read_uploaded_preview(master_file)
        if not master_preview.empty:
            st.dataframe(master_preview, width="stretch", hide_index=True)
            valid_master = master_preview[master_preview.get("Normalized Contact Number", master_preview["Contact Number"]).fillna("").astype(str).str.strip().ne("")]
            if st.button("Confirm & Import to Master History", type="primary", disabled=valid_master.empty, key="confirm_master_history"):
                result = import_leads(valid_master, master_file.name, master_file.getvalue(), import_type="master")
                if result["status"] == "success": st.success(f"Imported {result['count']} historical records.")
                else: st.error(result["message"])
        for message in master_errors: st.warning(message)


if page == "📈 Daily Analysis":
    from datetime import date
    from modules.phone_utils import normalize_indian_phone

    st.header("📈 Daily Analysis")
    st.caption("Today's uploaded leads compared with Master History and today's other uploads.")

    metrics, daily_trend = get_daily_analysis()
    daily_all = get_leads_by_type("daily")
    master_all = get_leads_by_type("master")

    # Count today's uploads using Imported At (upload date), not the lead's campaign date.
    if not daily_all.empty and "Imported At" in daily_all.columns:
        imported_dates = pd.to_datetime(daily_all["Imported At"], errors="coerce")
        today_daily = daily_all.loc[imported_dates.dt.date == date.today()].copy()
    else:
        today_daily = pd.DataFrame(columns=daily_all.columns)

    def normalized_set(frame):
        if frame.empty or "Contact Number" not in frame.columns:
            return set()
        return {
            value for value in frame["Contact Number"].fillna("").astype(str).map(normalize_indian_phone)
            if value
        }

    master_numbers = normalized_set(master_all)
    today_numbers = today_daily["Contact Number"].fillna("").astype(str).map(normalize_indian_phone) if not today_daily.empty else pd.Series(dtype=str)
    valid_today = today_numbers[today_numbers.astype(bool)]
    historical_match_mask = valid_today.isin(master_numbers)
    historical_repeat_rows = int(historical_match_mask.sum())
    historical_repeat_unique = int(valid_today[historical_match_mask].nunique())
    today_repeat_rows = int(valid_today.duplicated(keep="first").sum())
    today_unique_numbers = int(valid_today.nunique())
    new_lead_rows = int((~historical_match_mask).sum())

    st.subheader("Today's Upload Performance")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("📥 Today's Uploaded Leads", len(today_daily))
    c2.metric("🔁 Matched with Master History", historical_repeat_rows,
              help="Today's lead rows whose normalized contact number already exists in Master History.")
    c3.metric("✨ New Leads vs Master History", new_lead_rows)
    c4.metric("⚠️ Repeated Within Today's Uploads", today_repeat_rows,
              help="Extra occurrences after the first occurrence of a number in today's uploads.")

    c5, c6 = st.columns(2)
    c5.metric("Unique Numbers Today", today_unique_numbers)
    c6.metric("Unique Numbers Matching History", historical_repeat_unique)

    if historical_repeat_rows:
        st.subheader("Today's Leads Already Present in Master History")
        repeated_today = today_daily.copy()
        repeated_today["Normalized Contact Number"] = repeated_today["Contact Number"].fillna("").astype(str).map(normalize_indian_phone)
        repeated_today = repeated_today[repeated_today["Normalized Contact Number"].isin(master_numbers)]
        st.dataframe(repeated_today, width="stretch", hide_index=True)
        st.download_button(
            "Download Today's Historical Matches CSV",
            repeated_today.to_csv(index=False).encode("utf-8-sig"),
            "todays_master_history_matches.csv",
            "text/csv",
        )
    else:
        st.success("No contact numbers from today's uploads were found in Master History.")

    st.divider()
    st.subheader("All Daily Uploads Overview")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("All Daily Leads", metrics.get("total") or 0)
    c2.metric("All-time Unique Numbers", metrics.get("unique_numbers") or 0)
    c3.metric("Facebook Leads", metrics.get("facebook") or 0)
    c4.metric("Instagram Leads", metrics.get("instagram") or 0)

    if not daily_trend.empty:
        st.subheader("Daily Lead Trend")
        st.dataframe(daily_trend, width="stretch", hide_index=True)
        trend_fig = px.area(
            daily_trend, x="day", y="total_leads",
            color_discrete_sequence=["#22d3ee"],
            labels={"day": "Upload date", "total_leads": "Leads"},
            title="Daily upload trend",
        )
        trend_fig.update_traces(line=dict(color="#22d3ee", width=3),
                                fillcolor="rgba(34,211,238,.16)",
                                hovertemplate="%{x}<br><b>%{y:,}</b> leads<extra></extra>")
        style_chart(trend_fig, 370)
        st.plotly_chart(trend_fig, use_container_width=True, config={"displayModeBar": False})
    elif daily_all.empty:
        st.info("No daily uploads available yet.")


if page == "🔍 Daily Duplicates":
    st.header("🔍 Daily Duplicates")
    st.caption("Option A: compares daily uploads with Master History and detects repeats within daily uploads.")
    daily_duplicates = get_daily_duplicate_report()
    if daily_duplicates:
        summary = pd.DataFrame([{k:v for k,v in item.items() if k != "Daily Occurrence History"} for item in daily_duplicates])
        st.metric("Numbers Requiring Review", len(summary))
        st.dataframe(summary, width="stretch", hide_index=True)
        st.divider()
        selected = st.selectbox("View daily occurrence history", range(len(daily_duplicates)), format_func=lambda i: f"{daily_duplicates[i]['Contact Number']} — {daily_duplicates[i]['Duplicate Type']}", key="daily_duplicate_select")
        chosen = daily_duplicates[selected]
        st.write(f"**Master History occurrences:** {chosen['Master History Occurrences']}")
        st.write(f"**Daily occurrences:** {chosen['Daily Occurrences']}")
        st.write(f"**Total occurrences:** {chosen['Total Occurrences']}")
        st.write(f"**Last repeated date:** {chosen['Last Repeated Date']}")
        st.dataframe(chosen["Daily Occurrence History"], width="stretch", hide_index=True)
        st.download_button("Download Daily Duplicates CSV", summary.to_csv(index=False).encode("utf-8-sig"), "daily_duplicates.csv", "text/csv")
    else:
        st.success("No daily duplicates or historical matches found.")


if page == "🗃️ Lead Database":
    # --------------------------------------------------
    # MASTER DATABASE
    # --------------------------------------------------

    st.header("📋 Master Database")

    master_data = get_all_leads()

    if not master_data.empty:

        st.metric("Total Leads in Database", len(master_data))

        st.subheader("Search Leads")

        st.session_state.setdefault("master_search", "")
        st.session_state.setdefault("master_platform", "All")
        st.session_state.setdefault("master_city", "All")
        st.session_state.setdefault("master_country", "All")

        def clear_master_filters():
            st.session_state["master_search"] = ""
            st.session_state["master_platform"] = "All"
            st.session_state["master_city"] = "All"
            st.session_state["master_country"] = "All"

        search_text = st.text_input(
            "Search by Name, Contact Number, City or Country",
            placeholder="Enter name, phone number, city or country...",
            key="master_search"
        )

        col1, col2, col3 = st.columns(3)

        platforms = ["All"] + sorted(
            master_data["Platform"].dropna().unique().tolist()
        )

        cities = ["All"] + sorted(
            master_data["City"].dropna().unique().tolist()
        )

        countries = ["All"] + sorted(
            master_data["Country"].dropna().unique().tolist()
        )

        with col1:
            selected_platform = st.selectbox(
                "Filter by Platform",
                platforms,
                key="master_platform"
            )

        with col2:
            selected_city = st.selectbox(
                "Filter by City",
                cities,
                key="master_city"
            )

        with col3:
            selected_country = st.selectbox(
                "Filter by Country",
                countries,
                key="master_country"
            )

        st.button(
            "🔄 Clear All Filters",
            on_click=clear_master_filters
        )

        filtered_data = master_data.copy()

        if search_text:
            search_columns = [
                "Name",
                "Contact Number",
                "City",
                "Country"
            ]

            mask = filtered_data[search_columns].fillna("").apply(
                lambda column: column.str.contains(
                    search_text,
                    case=False,
                    regex=False
                )
            ).any(axis=1)

            filtered_data = filtered_data[mask]

        if selected_platform != "All":
            filtered_data = filtered_data[
                filtered_data["Platform"] == selected_platform
            ]

        if selected_city != "All":
            filtered_data = filtered_data[
                filtered_data["City"] == selected_city
            ]

        if selected_country != "All":
            filtered_data = filtered_data[
                filtered_data["Country"] == selected_country
            ]

        st.write(f"Showing {len(filtered_data)} leads")

        st.dataframe(
            filtered_data,
            width="stretch",
            hide_index=True
        )

        st.download_button(
            "📥 Download Filtered Leads CSV",
            data=filtered_data.to_csv(index=False).encode("utf-8-sig"),
            file_name="filtered_leads.csv",
            mime="text/csv"
        )

    else:
        st.info("No leads available in the Master Database.")


    st.divider()

    # --------------------------------------------------
    # ADVANCED DATA EXPLORER
    # --------------------------------------------------

    st.header("🧭 Advanced Data Explorer")
    st.write(
        "Explore the complete master database with detailed search, filters, "
        "sorting and export options. This section does not modify or delete records."
    )

    if not master_data.empty:

        explorer_data = master_data.copy()

        # Search across all available columns.
        explorer_search = st.text_input(
            "Search across all lead details",
            placeholder="Name, contact number, city, campaign, ad name...",
            key="explorer_search"
        )

        filter_columns = [
            ("Country", "Country"),
            ("City", "City"),
            ("Platform", "Platform"),
            ("Campaign Name", "Campaign Name"),
            ("Ad Name", "Ad Name")
        ]

        available_filters = [
            (label, column) for label, column in filter_columns
            if column in explorer_data.columns
        ]

        filter_widgets = st.columns(min(3, max(1, len(available_filters))))
        selected_filters = {}

        for index, (label, column) in enumerate(available_filters):
            options = sorted(
                explorer_data[column].fillna("").astype(str).unique().tolist(),
                key=lambda value: value.casefold()
            )
            options = ["All"] + options
            with filter_widgets[index % len(filter_widgets)]:
                selected_filters[column] = st.selectbox(
                    f"Filter by {label}",
                    options,
                    key=f"explorer_filter_{column.lower().replace(' ', '_')}"
                )

        if explorer_search.strip():
            search_mask = explorer_data.fillna("").astype(str).apply(
                lambda column: column.str.contains(
                    explorer_search.strip(),
                    case=False,
                    regex=False
                )
            ).any(axis=1)
            explorer_data = explorer_data[search_mask]

        for column, selected_value in selected_filters.items():
            if selected_value != "All":
                explorer_data = explorer_data[
                    explorer_data[column].fillna("").astype(str) == selected_value
                ]

        st.divider()
        sort_col1, sort_col2 = st.columns(2)

        with sort_col1:
            sort_column = st.selectbox(
                "Sort records by",
                explorer_data.columns.tolist(),
                key="explorer_sort_column"
            )

        with sort_col2:
            sort_order = st.selectbox(
                "Sort order",
                ["Ascending", "Descending"],
                key="explorer_sort_order"
            )

        explorer_data = explorer_data.sort_values(
            by=sort_column,
            ascending=(sort_order == "Ascending"),
            kind="stable",
            na_position="last"
        )

        default_columns = [
            column for column in [
                "Name", "Contact Number", "City", "Country",
                "Ad Name", "Campaign Name", "Date", "Platform"
            ] if column in explorer_data.columns
        ]

        visible_columns = st.multiselect(
            "Choose columns to display",
            options=explorer_data.columns.tolist(),
            default=default_columns,
            key="explorer_visible_columns"
        )

        st.metric("Matching Records", len(explorer_data))

        if visible_columns:
            st.dataframe(
                explorer_data[visible_columns],
                width="stretch",
                hide_index=True
            )
        else:
            st.info("Select at least one column to display the records.")

        export_csv = explorer_data.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "📥 Export Explorer Results as CSV",
            data=export_csv,
            file_name="advanced_data_explorer.csv",
            mime="text/csv",
            key="explorer_export_csv"
        )

        # Excel export is generated in memory; no extra file is written to disk.
        import io
        excel_buffer = io.BytesIO()
        with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
            explorer_data.to_excel(writer, index=False, sheet_name="Lead Data")

        st.download_button(
            "📊 Export Explorer Results as Excel",
            data=excel_buffer.getvalue(),
            file_name="advanced_data_explorer.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="explorer_export_excel"
        )

    else:
        st.info("Import leads to use the Advanced Data Explorer.")


    st.divider()


if page == "🔍 Duplicate Intelligence":
    # --------------------------------------------------
    # DUPLICATE INTELLIGENCE
    # --------------------------------------------------

    st.header("🔍 Duplicate Intelligence")
    st.caption("Duplicate details load only for the number you select, keeping navigation responsive.")

    duplicate_report = get_duplicate_report()

    if duplicate_report:
        st.subheader("Duplicate Contact Number Summary")

        summary_data = []
        for item in duplicate_report:
            summary_data.append({
                "Repeated Number": item.get("Repeated Number", ""),
                "Total Occurrences": item.get("Total Occurrences", 0),
                "Extra Repeats": item.get("Extra Repeats", 0),
                "Last Repeated Date": item.get("Last Repeated Date", ""),
                "Last Master DB Row": item.get("Last Master DB Row", "")
            })

        st.dataframe(
            pd.DataFrame(summary_data),
            width="stretch",
            hide_index=True
        )

        st.divider()
        st.subheader("View One Number's Occurrence History")

        selected_index = st.selectbox(
            "Select a repeated contact number",
            options=list(range(len(duplicate_report))),
            format_func=lambda index: (
                f'{duplicate_report[index].get("Repeated Number", "Unknown")} '
                f'- {duplicate_report[index].get("Total Occurrences", 0)} occurrences'
            ),
            key="duplicate_history_selection"
        )

        selected_item = duplicate_report[selected_index]
        st.write("**Normalized Number:**", selected_item.get("Normalized Number", "Not available"))
        st.write("**Number Formats:**", selected_item.get("Number Formats", "Not available"))

        occurrences = selected_item.get("Occurrences")
        if isinstance(occurrences, pd.DataFrame) and not occurrences.empty:
            st.dataframe(
                occurrences,
                width="stretch",
                hide_index=True
            )
        else:
            st.info("Detailed occurrence history is not available for this duplicate entry. The summary is still shown.")

        st.info(
            "Duplicate records are only reported here. "
            "No original records are deleted."
        )
    else:
        st.success("No duplicate contact numbers found yet.")

    st.divider()


if page == "📁 Import History":
    # --------------------------------------------------
    # ZIP UPLOAD HISTORY
    # --------------------------------------------------

    st.header("📁 ZIP Upload History")

    upload_history = get_upload_history()

    if not upload_history.empty:

        st.metric(
            "Total ZIP Imports",
            len(upload_history)
        )

        st.metric(
            "Total Imported Records",
            upload_history["Total Records"].sum()
        )

        st.subheader("Import History")

        st.dataframe(
            upload_history,
            width="stretch",
            hide_index=True
        )

        st.download_button(
            "📥 Download Upload History CSV",
            data=upload_history.to_csv(index=False).encode("utf-8-sig"),
            file_name="upload_history.csv",
            mime="text/csv"
        )

    else:
        st.info("No ZIP import history available yet.")


    st.divider()


if page == "💾 Backup & Restore":
    # --------------------------------------------------
    # DATABASE BACKUP
    # --------------------------------------------------

    st.header("💾 Database Backup")

    st.write(
        "Create a safe backup of your Master Database "
        "and download it to your computer."
    )

    if st.button("📦 Create Database Backup", type="primary"):

        try:
            backup_path = create_database_backup()

            st.success("Database backup created successfully!")

            st.write("Backup File:", backup_path.name)

            with open(backup_path, "rb") as backup_file:
                backup_bytes = backup_file.read()

            st.download_button(
                "⬇️ Download Database Backup",
                data=backup_bytes,
                file_name=backup_path.name,
                mime="application/octet-stream"
            )

        except Exception as e:
            st.error(f"Backup failed: {e}")


    st.divider()

    # --------------------------------------------------
    # RESTORE DATABASE BACKUP
    # --------------------------------------------------

    st.header("♻️ Restore Database Backup")

    st.warning(
        "Restoring a backup will replace the current Master Database. "
        "A safety backup of the current database will be created automatically."
    )

    uploaded_backup = st.file_uploader(
        "Upload a database backup (.db)",
        type=["db"],
        key="restore_backup"
    )

    if uploaded_backup is not None:

        if st.button("♻️ Restore Database", type="primary"):

            try:
                restore_database_backup(uploaded_backup)

                st.success("Database restored successfully!")
                st.info("Refresh the page to view the restored data.")

            except Exception as e:
                st.error(f"Restore failed: {e}")


    st.divider()


if page == "🧹 Clear Test Data":
    # --------------------------------------------------
    # CLEAR TEST DATA (USE BEFORE MAIN DATA IMPORT ONLY)
    # --------------------------------------------------

    st.header("🧹 Clear Test Data")
    st.warning(
        "This action deletes ALL leads and ZIP upload history currently in the database. "
        "Use this only if the database contains test/sample imports and before importing "
        "your real data. A backup is created automatically first."
    )

    confirm_clear = st.checkbox(
        "I confirm that the current database contains only test data and I want to clear ALL records.",
        key="confirm_clear_test_data"
    )

    if st.button(
        "🧹 Create Backup & Clear Test Data",
        type="primary",
        disabled=not confirm_clear
    ):
        try:
            clear_result = clear_test_data()
            st.success(
                f"Test data cleared. {clear_result['leads_deleted']} lead records and "
                f"{clear_result['imports_deleted']} ZIP history records removed."
            )
            st.info(
                f"Safety backup created: {clear_result['backup_path'].name}. "
                "Keep this backup in case you need to restore the previous database."
            )
        except Exception as e:
            st.error(f"Could not clear test data: {e}")

