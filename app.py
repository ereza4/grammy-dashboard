import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import base64
from pathlib import Path


# ==========================================
# 1. DASHBOARD CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Grammy Awards Dashboard",
    page_icon="🏆",
    layout="wide"
)

sns.set_theme(
    style="darkgrid",
    rc={
        "figure.facecolor": "#1B1D22",
        "axes.facecolor": "#1B1D22",
        "axes.edgecolor": "#57492D",
        "axes.labelcolor": "#F5F5F5",
        "text.color": "#F5F5F5",
        "xtick.color": "#CCCCCC",
        "ytick.color": "#CCCCCC",
        "grid.color": "#32343A",
        "legend.facecolor": "#1B1D22",
        "legend.edgecolor": "#57492D"
    }
)

# Custom Grammy banner
banner_path = (
    Path(__file__).parent / "assets" / "grammy-banner.png"
)

banner_background = (
    "linear-gradient(120deg, #101114, #49391C)"
)

if banner_path.exists():

    banner_base64 = base64.b64encode(
        banner_path.read_bytes()
    ).decode()

    banner_background = (
        f"url('data:image/png;base64,{banner_base64}')"
    )

st.markdown("""
<style>

.block-container {
    padding-top: 3.5rem;
    padding-bottom: 2rem;
}

.grammy-hero {
    background-size: cover;
    background-position: center right;
    background-repeat: no-repeat;
    box-sizing: border-box;
    border: 1px solid #57492D;
    border-radius: 18px;
    padding: 45px 35px;
    min-height: 240px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.grammy-hero h1 {
    font-family: Georgia, serif;
    color: #E8C66B;
    font-size: clamp(28px, 4vw, 48px);
    margin: 0;
    max-width: 65%;
}

.grammy-hero p {
    color: #DDDDDD;
    font-size: 16px;
    max-width: 58%;
}

@media (max-width: 650px) {
    .grammy-hero { padding: 24px 16px; min-height: 175px; }
    .grammy-hero h1 { max-width: 80%; font-size: 26px; }
    .grammy-hero p { max-width: 76%; font-size: 13px; }
}

</style>
""", unsafe_allow_html=True)

# The HTML is a single uninterrupted block, so Markdown cannot
# interpret indented paragraphs as code.
hero_html = (
    f'<div class="grammy-hero" style="background-image: {banner_background};">'
    '<h1>Grammy Awards<br>Analytics Dashboard</h1>'
    '<p>Explore nominations, award wins and the evolution of music.</p>'
    '<p style="color:#D4AF37;">1959 — 2026</p>'
    '</div>'
)
st.markdown(hero_html, unsafe_allow_html=True)

st.caption("Source: [Grammy Awards: Nominations, Winners & Credits](https://www.kaggle.com/datasets/kaitoland/grammy-awards-nominations-winners-and-credits) — kaitoland (2026); Wikipedia contributors (CC BY-SA 4.0) and Wikidata (CC0). Unofficial educational project; 10 selected award categories.")


# ==========================================
# 2. CSV FILE UPLOAD
# ==========================================

uploaded_file = st.file_uploader(
    "Upload Grammy Awards CSV file",
    type=["csv"]
)

if uploaded_file is not None:

    # Read CSV file
    try:
        df = pd.read_csv(uploaded_file)

    except Exception:
        st.error("Unable to read the CSV file.")
        st.stop()

    if df.empty:
        st.warning("The uploaded dataset is empty.")
        st.stop()

    st.success("Dataset uploaded successfully!")

    # Remove spaces from column names
    df.columns = df.columns.str.strip()

    # Validate required columns
    required_columns = [
        "nomination_id",
        "ceremony_year",
        "category",
        "performing_artists",
        "result",
        "work_title",
        "credits_text"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        st.error(
            "Missing required columns: "
            + ", ".join(missing_columns)
        )
        st.stop()

    # Preserve the original dataset
    original_df = df.copy()


    # ==========================================
    # 3. DATA CLEANING
    # ==========================================

    original_rows = len(df)
    missing_before = int(df.isnull().sum().sum())
    duplicates = int(df.duplicated().sum())

    # Remove unnecessary spaces from text values
    for column in df.select_dtypes(
        include=["object", "string"]
    ).columns:
        df[column] = df[column].str.strip()

    # Replace empty strings with missing values
    df = df.replace("", pd.NA)

    # Standardize result values
    df["result"] = df["result"].astype("string").str.lower()

    # Convert year to numerical format
    df["ceremony_year"] = pd.to_numeric(
        df["ceremony_year"],
        errors="coerce"
    )

    # Remove rows with missing essential information
    df = df.dropna(subset=[
        "nomination_id",
        "ceremony_year",
        "category",
        "performing_artists",
        "result"
    ])

    # Remove duplicate rows
    df = df.drop_duplicates()

    # Handle missing work titles
    df["work_title"] = df["work_title"].fillna(
        "Not applicable / unavailable"
    )

    # Handle missing credits
    df["credits_text"] = df["credits_text"].fillna(
        "Not available"
    )

    # Convert year to integer
    df = df[df["ceremony_year"].between(1900, 2100) & (df["ceremony_year"] % 1 == 0)].copy()
    df["ceremony_year"] = df["ceremony_year"].astype(int)

    # Reset dataset index
    df = df.reset_index(drop=True)

    missing_after = int(df.isnull().sum().sum())

    if df.empty:
        st.warning("No data remains after cleaning.")
        st.stop()


    # ==========================================
    # 4. SIDEBAR FILTERS
    # ==========================================

    st.sidebar.header("Dashboard Filters")

    # Year range filter
    min_year = int(df["ceremony_year"].min())
    max_year = int(df["ceremony_year"].max())

    if min_year < max_year:

        selected_years = st.sidebar.slider(
            "Select year range",
            min_value=min_year,
            max_value=max_year,
            value=(min_year, max_year)
        )

    else:
        selected_years = (min_year, max_year)

    # Category filter
    categories = sorted(df["category"].unique())

    selected_categories = st.sidebar.multiselect(
        "Select categories",
        options=categories,
        default=categories
    )

    # Result filter
    selected_result = st.sidebar.selectbox(
        "Select result",
        [
            "All",
            "Winners",
            "Nominees without a win",
            "Revoked",
            "Withdrawn"
        ]
    )

    # Number of artists in the ranking
    top_n = st.sidebar.slider(
        "Number of top artist entries",
        min_value=5,
        max_value=20,
        value=10
    )

    # Apply year and category filters
    base_df = df[
        (df["ceremony_year"].between(
            selected_years[0],
            selected_years[1]
        )) &
        (df["category"].isin(selected_categories))
    ].copy()

    filtered_df = base_df.copy()

    # Apply result filter
    result_mapping = {
        "Winners": "won",
        "Nominees without a win": "nominated",
        "Revoked": "won_revoked",
        "Withdrawn": "withdrawn"
    }

    if selected_result != "All":

        filtered_df = filtered_df[
            filtered_df["result"] ==
            result_mapping[selected_result]
        ]

    if filtered_df.empty:
        st.warning(
            "No data matches the selected filters."
        )
        st.stop()


    # ==========================================
    # 5. DASHBOARD STATISTICS
    # ==========================================

    st.header("Grammy Awards Overview")

    total_nominations = len(filtered_df)

    total_winners = int(
        (filtered_df["result"] == "won").sum()
    )

    total_artist_entries = (
        filtered_df["performing_artists"].nunique()
    )

    total_categories = (
        filtered_df["category"].nunique()
    )

    # Calculate win rate before applying result filter
    base_winners = (
        base_df["result"] == "won"
    ).sum()

    win_rate = (
        base_winners / len(base_df) * 100
        if len(base_df) > 0
        else 0
    )

    # Display KPI cards
    kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)

    kpi1.metric(
        "Selected Nominations",
        f"{total_nominations:,}",
        border=True
    )

    kpi2.metric(
        "Award Wins",
        f"{total_winners:,}",
        border=True
    )

    kpi3.metric(
        "Unique Artist Entries",
        f"{total_artist_entries:,}",
        border=True
    )

    kpi4.metric(
        "Categories",
        total_categories,
        border=True
    )

    kpi5.metric(
        "Win Rate",
        f"{win_rate:.1f}%",
        border=True
    )

    st.caption(
        "Win rate is calculated for the selected years "
        "and categories, independently of the result filter."
    )

    st.divider()


    # ==========================================
    # 6. DATA VISUALIZATION
    # ==========================================

    st.header("Data Visualization")

    chart_col1, chart_col2 = st.columns(2)


    # ------------------------------------------
    # 6.1 BAR CHART - NOMINATIONS BY CATEGORY
    # ------------------------------------------

    with chart_col1:

        st.subheader("Nominations by Category")

        category_counts = (
            filtered_df["category"].value_counts()
        )

        fig, ax = plt.subplots(figsize=(8, 5))

        sns.barplot(
            x=category_counts.values,
            y=category_counts.index,
            color="#D4AF37",
            saturation=1,
            edgecolor="#1B1D22",
            ax=ax
        )

        ax.set_xlabel("Number of Nominations")
        ax.set_ylabel("Category")

        for container in ax.containers:
            ax.bar_label(
                container,
                padding=4,
                color="#E8C66B",
                fontsize=9
            )

        ax.margins(x=0.15)

        fig.tight_layout()

        st.pyplot(fig)

        plt.close(fig)


    # ------------------------------------------
    # 6.2 BAR CHART - TOP WINNING ARTIST ENTRIES
    # ------------------------------------------

    with chart_col2:

        st.subheader(
            f"Top {top_n} Winning Artist Entries"
        )

        winners = filtered_df[
            filtered_df["result"] == "won"
        ]

        top_artists = (
            winners["performing_artists"]
            .value_counts()
            .head(top_n)
        )

        if not top_artists.empty:

            fig, ax = plt.subplots(figsize=(8, max(5, len(top_artists) * 0.36)))

            sns.barplot(
                x=top_artists.values,
                y=top_artists.index,
                color="#D4AF37",
                saturation=1,
                edgecolor="#1B1D22",
                ax=ax
            )

            ax.set_xlabel("Award Wins")
            ax.set_ylabel("Artist")

            for container in ax.containers:
                ax.bar_label(
                    container,
                    padding=4,
                    color="#E8C66B",
                    fontsize=9
                )

            ax.margins(x=0.15)

            fig.tight_layout()

            st.pyplot(fig)

            plt.close(fig)

        else:

            st.info(
                "No winners in the selected data."
            )


    # ------------------------------------------
    # 6.3 LINE CHART - AWARD TRENDS
    # ------------------------------------------

    st.subheader("Award Trends Over Time")

    nominations_by_year = (
        filtered_df.groupby("ceremony_year").size()
    )

    winners_by_year = (
        filtered_df[filtered_df["result"] == "won"]
        .groupby("ceremony_year")
        .size()
        .reindex(nominations_by_year.index, fill_value=0)
    )

    fig, ax = plt.subplots(figsize=(12, 4))

    ax.plot(
        nominations_by_year.index,
        nominations_by_year.values,
        label="Nominations",
        color="#C49A48",
        marker="o",
        markersize=3,
        linewidth=2
    )

    ax.plot(
        winners_by_year.index,
        winners_by_year.values,
        label="Award Wins",
        color="#8BAAC4",
        linestyle="--",
        marker="o",
        markersize=2,
        linewidth=2
    )

    ax.set_xlabel("Year")
    ax.set_ylabel("Count")
    ax.legend()

    fig.tight_layout()

    st.pyplot(fig)

    plt.close(fig)

    if selected_result == "Winners":

        st.caption(
            "Both lines overlap when only winners "
            "are selected."
        )


    # ------------------------------------------
    # 6.4 DONUT CHART - RESULT DISTRIBUTION
    # ------------------------------------------

    st.subheader("Result Distribution")

    result_labels = {
        "nominated": "Nominated",
        "won": "Won",
        "won_revoked": "Revoked",
        "withdrawn": "Withdrawn"
    }

    result_counts = (
        filtered_df["result"]
        .replace(result_labels)
        .value_counts()
    )

    result_colors = {
        "Nominated": "#34495E",
        "Won": "#C49A48",
        "Revoked": "#E74C3C",
        "Withdrawn": "#95A5A6"
    }

    colors = [
        result_colors.get(label, "#7F8C8D")
        for label in result_counts.index
    ]

    fig, ax = plt.subplots(figsize=(10, 3.8))

    wedges, _ = ax.pie(
        result_counts.values,
        colors=colors,
        startangle=90,
        wedgeprops={"width": 0.28, "edgecolor": "#1B1D22", "linewidth": 1}
    )

    ax.text(0, 0.08, f"{len(filtered_df):,}",
            ha="center", va="center", fontsize=24,
            fontweight="bold", color="#E8C66B")
    ax.text(0, -0.18, "Selected nominations",
            ha="center", va="center", fontsize=9, color="#CCCCCC")

    legend_labels = [
        f"{label}: {count:,} ({count / len(filtered_df) * 100:.2f}%)"
        for label, count in result_counts.items()
    ]
    ax.legend(wedges, legend_labels, loc="center left",
              bbox_to_anchor=(1, 0.5), frameon=False, fontsize=10)

    ax.set_aspect("equal")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


    # ------------------------------------------
    # 6.5 HEATMAP - CATEGORY AND DECADE
    # ------------------------------------------

    st.subheader(
        "Nominations by Decade and Category"
    )

    heatmap_df = filtered_df.copy()

    # Convert years into decades
    heatmap_df["decade"] = (
        heatmap_df["ceremony_year"] // 10 * 10
    ).astype(int)

    # Create frequency table
    pivot_table = pd.crosstab(
        heatmap_df["category"],
        heatmap_df["decade"]
    )

    fig, ax = plt.subplots(figsize=(12, 6))

    sns.heatmap(
        pivot_table,
        annot=True,
        fmt="d",
        cmap="YlOrBr",
        linewidths=0.5,
        linecolor="#1B1D22",
        vmin=0,
        ax=ax
    )

    ax.set_xlabel("Decade")
    ax.set_ylabel("Category")

    fig.tight_layout()

    st.pyplot(fig)

    plt.close(fig)

    st.divider()


    # ==========================================
    # 7. DATA CLEANING REPORT
    # ==========================================

    with st.expander("Data Cleaning Report"):

        clean1, clean2, clean3, clean4 = st.columns(4)

        clean1.metric(
            "Original Rows",
            original_rows,
            border=True
        )

        clean2.metric(
            "Cleaned Rows",
            len(df),
            border=True
        )

        clean3.metric(
            "Missing Before",
            missing_before,
            border=True
        )

        clean4.metric(
            "Missing After",
            missing_after,
            border=True
        )

        st.write(
            "Original duplicate rows:",
            duplicates,
        )

        st.write(
            "Missing values handled:",
            missing_before - missing_after
        )

        st.write(
            "Rows removed:",
            original_rows - len(df)
        )

        st.success(
            "Data cleaning completed successfully!"
        )

        st.caption(
            "Missing reference information is retained "
            "when it is not required for the analysis."
        )

        # Detailed missing values report
        missing_report = pd.DataFrame({
            "Before Cleaning": original_df.isnull().sum(),
            "After Cleaning": df.isnull().sum()
        })

        st.dataframe(missing_report)

        st.markdown("### Cleaning Methods")

        st.markdown("""
        - Column names standardized
        - Unnecessary spaces removed
        - Empty strings handled
        - Year converted to numerical format
        - Missing essential values removed
        - Duplicate rows removed
        - Missing work titles and credits handled
        """)


    # ==========================================
    # 8. DATASET EXPLORER
    # ==========================================

    st.header("Dataset Explorer")

    tab1, tab2, tab3 = st.tabs([
        "Original Dataset",
        "Cleaned Dataset",
        "Filtered Dataset"
    ])

    with tab1:

        st.write("Number of rows:", len(original_df))
        st.write(
            "Number of columns:",
            original_df.shape[1]
        )

        st.dataframe(original_df)

    with tab2:

        st.write("Number of rows:", len(df))

        st.dataframe(df)

    with tab3:

        st.write("Selected rows:", len(filtered_df))

        st.dataframe(filtered_df)


    # ==========================================
    # 9. DOWNLOAD FILTERED DATA
    # ==========================================

    csv_data = filtered_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Filtered CSV",
        data=csv_data,
        file_name="filtered_grammy_data.csv",
        mime="text/csv"
    )

    st.caption("CSV derived from the Kaggle dataset; Wikipedia contributors (CC BY-SA 4.0), Wikidata (CC0). Cleaning and filters applied.")
    st.divider()

    st.caption(
        "Grammy Awards Analytics Dashboard | "
        "Built with Python, Pandas, Streamlit, "
        "Matplotlib and Seaborn"
    )

else:

    st.info("Please upload a CSV file to begin.")
