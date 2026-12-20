import streamlit as st
import plotly.express as px
import pandas as pd
import numpy as np
import os
import pandas as pd
from sqlalchemy import text
from database.db import engine
from chatbot.chatbot import chatbot
from database.google_drive import download_drive_file
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

@st.cache_data(show_spinner=False)
def load_drive_plot(file_path):

    drive_path = str(file_path).replace("\\", "/").strip()

    if "/Plots/" in drive_path:
        drive_path = "Plots/" + drive_path.split("/Plots/", 1)[1]
    elif drive_path.startswith("Plots/"):
        pass
    elif drive_path.startswith("COVID19_Transcriptomics_DB/Plots/"):
        drive_path = drive_path.split("COVID19_Transcriptomics_DB/", 1)[1]

    local_path = download_drive_file(drive_path)

    with Image.open(local_path) as img:
        # Resize before caching to reduce Streamlit Cloud memory usage
        img.thumbnail((1600, 1600))

        # Convert to a compact RGB image before caching
        return img.convert("RGB").copy()
# ==========================
# Sidebar Navigation
# ==========================

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Navigation",
    [
        "Home",
        "Gene Search",
        "Dataset Explorer",
        "AI Assistant"
    ]
)



# =====================================================
# HOME PAGE
# =====================================================

if page == "Home":

    st.markdown("""
    <style>

    .hero{
        background:linear-gradient(135deg,#0F4C81,#1E88E5);
        padding:50px;
        border-radius:20px;
        color:white;
        text-align:center;
        margin-bottom:30px;
    }

    .hero h1{
        font-size:50px;
        font-weight:700;
        margin-bottom:10px;
    }

    .hero h3{
        font-weight:400;
        color:#E3F2FD;
    }

    .card{

        background:white;

        padding:25px;

        border-radius:18px;

        box-shadow:0px 5px 15px rgba(0,0,0,0.12);

        text-align:center;

        margin-bottom:20px;

        transition:0.3s;
    }

    .card:hover{

        transform:translateY(-5px);

        box-shadow:0px 8px 18px rgba(0,0,0,0.18);

    }

    .feature{

        background:#F8FAFC;

        border-radius:15px;

        padding:20px;

        border-left:6px solid #1E88E5;

        margin-bottom:15px;

    }

    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="hero">

    <h1>COVID-19 Transcriptomics Database</h1>

    <h3>
    A comprehensive transcriptomics resource integrating
    Differential Expression &bull; WGCNA &bull; GO &bull; KEGG &bull; GSEA
    from publicly available COVID-19 RNA-seq datasets from GEO, SRA and EMBL.
    </h3>

    <p style="font-size:20px; margin-top:20px;">
    🤖 <b>Featuring an integrated AI-powered conversational assistant</b><br>
    Natural language gene search, dataset exploration,
    comparative transcriptomic analysis and biological interpretation.
    </p>

    <p style="font-size:18px; margin-top:20px;">
    🧬 Gene Search &nbsp;&nbsp; | &nbsp;&nbsp;
    📊 Differential Expression &nbsp;&nbsp; | &nbsp;&nbsp;
    🧩 WGCNA Modules &nbsp;&nbsp; | &nbsp;&nbsp;
    🛣 KEGG &nbsp;&nbsp; | &nbsp;&nbsp;
    🌱 GO Enrichment &nbsp;&nbsp; | &nbsp;&nbsp;
    📈 GSEA &nbsp;&nbsp; | &nbsp;&nbsp;
    🤖 AI Chatbot
    </p>

    </div>
    """, unsafe_allow_html=True)

    st.markdown("## 📊 Database Summary")

    c1,c2,c3,c4,c5,c6=st.columns(6)

    c1.metric("Genes","28,209")

    c2.metric("Datasets","12")

    c3.metric("Samples","43")

    c4.metric("Conditions","5")

    c5.metric("Modules","36")

    c6.metric("Countries","8")

    st.markdown("---")

    st.markdown("## 🔬 Available Features")

    col1,col2,col3=st.columns(3)

    with col1:

        st.markdown("""

        <div class="card">

        <h2>🧬</h2>

        <h3>Gene Search</h3>

        Search any gene and explore

        differential expression,

        GO, KEGG and GSEA.

        </div>

        """,unsafe_allow_html=True)

    with col2:

        st.markdown("""

        <div class="card">

        <h2>📂</h2>

        <h3>Dataset Explorer</h3>

        Browse RNA-seq datasets

        from different

        countries and tissues.

        </div>

        """,unsafe_allow_html=True)

    with col3:

        st.markdown("""

        <div class="card">

        <h2>🧩</h2>

        <h3>WGCNA</h3>

        Explore co-expression

        modules and

        hub genes.

        </div>

        """,unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("""

    ## 📖 About the Database

    The **COVID-19 Transcriptomics Database** is a comprehensive web-based platform that integrates publicly available COVID-19 RNA-seq datasets from **GEO, SRA, and EMBL**. The datasets are processed through a standardized bioinformatics workflow to facilitate reproducible transcriptomic analyses across multiple COVID-19 studies.

    ### Key Features

    - 🧬 Differential Expression Analysis
    - 🌱 Gene Ontology (GO) Enrichment Analysis
    - 🛣 KEGG Pathway Enrichment Analysis
    - 📈 Gene Set Enrichment Analysis (GSEA)
    - 🧩 WGCNA Module and Hub Gene Exploration
    - 📊 Interactive tables and publication-quality visualizations
    - 💾 Downloadable analysis results

    ### 🤖 AI-Powered Conversational Assistant

    A unique feature of the platform is its **integrated AI-powered chatbot**, which enables users to interact with the database using natural language.

    The AI powered conversational assistant can assist users by:

    - 🔍 Searching genes, pathways, and datasets and compare them between countries using conversational queries
    - 📈 Explaining differential expression results
    - 🌱 Interpreting GO, KEGG, GSEA, and WGCNA analyses
    - 🧩 Retrieving information on hub genes and co-expression modules
    - 📊 Summarizing transcriptomic findings across datasets
    - ❓ Answering biological questions related to COVID-19 transcriptomics
    - 🧭 Guiding users through the database without requiring SQL knowledge or advanced bioinformatics expertise

    The integration of an AI conversational assistant makes transcriptomic data exploration more intuitive and accessible for researchers, clinicians, and students.

    """)
    st.info("""
    💬 Example Questions You Can Ask the AI Assistant

    🧬 Gene Queries
    • Show me genes upregulated in severe COVID-19.
    • In which datasets is IFITM3 differentially expressed?
    • Is CXCL10 a hub gene in any WGCNA module?

    📊 Comparative Analysis
    • Compare differential gene expression between Asia and Europe.
    • Which genes are commonly upregulated in datasets from India and Italy?
    • Compare GO enrichment results between the USA and China.
    • How do KEGG pathways differ between European and Asian COVID-19 cohorts?
    • Which country has the highest number of differentially expressed genes?

    🌱 Functional Analysis
    • Which GO terms are associated with IL6?
    • Which KEGG pathways contain STAT1?
    • Explain the biological significance of interferon signaling in COVID-19.
    • Summarize the GSEA results for severe COVID-19.

    🤖 Database Assistance
    • Which datasets contain severe COVID-19 samples?
    • Show all datasets from Europe.
    • Which WGCNA modules contain ACE2?
    • Find datasets generated from whole blood samples.
        """)

# ==========================
# PAGE 1: GENE SEARCH
# ==========================

if page == "Gene Search":

    st.title("COVID-19 Transcriptomics Database")

    gene = st.text_input("Enter Gene Symbol")

    if gene:

        # ==========================================
        # Gene Information
        # ==========================================

        gene_query = f"""
        SELECT *
        FROM genes
        WHERE LOWER(gene_symbol)=LOWER('{gene}')
        """

        gene_df = pd.read_sql(gene_query, engine)

        if len(gene_df) == 0:

            st.warning("Gene not found.")

        else:

            gene_id = int(gene_df.iloc[0]["gene_id"])
            # ==========================================
            # Summary Queries
            # ==========================================

            summary_query = text("""
            SELECT
                COUNT(DISTINCT dataset_id) AS n_datasets,
                MAX(ABS(log2fc)) AS max_log2fc,
                MIN(padj) AS min_padj
            FROM de_results
            WHERE gene_id = :gene_id
            """)

            hub_query = text("""
            SELECT DISTINCT d.country
            FROM gene_modules gm
            JOIN datasets d
            ON gm.dataset_id = d.dataset_id
            WHERE gm.gene_id = :gene_id
            AND gm.is_hub = TRUE
            ORDER BY d.country
            """)

            go_query = text("""
            SELECT COUNT(*) AS go_terms
            FROM go_results
            WHERE gene_list ILIKE :gene
            """)

            kegg_query = text("""
            SELECT COUNT(*) AS kegg_terms
            FROM kegg_results
            WHERE gene_list ILIKE :gene
            """)
            gsea_query = text("""
            SELECT COUNT(*) AS gsea_terms
            FROM gsea_results
            WHERE core_enrichment ILIKE :gene
            """)

            with engine.connect() as conn:

                summary_df = pd.read_sql_query(
                    summary_query,
                    conn,
                    params={"gene_id": gene_id}
                )

                hub_df = pd.read_sql_query(
                    hub_query,
                    conn,
                    params={"gene_id": gene_id}
                )

                go_count_df = pd.read_sql_query(
                    go_query,
                    conn,
                    params={"gene": f"%{gene}%"}
                )

                kegg_count_df = pd.read_sql_query(
                    kegg_query,
                    conn,
                    params={"gene": f"%{gene}%"}
                )
                gsea_count_df = pd.read_sql_query(
                    gsea_query,
                    conn,
                    params={
                        "gene": f"%{gene}%"
                    }
                )
           

            summary = summary_df.iloc[0]

            # ==========================================
            # Gene Summary Dashboard
            # ==========================================

            summary = summary_df.iloc[0]

            gene_name = gene_df.iloc[0]["gene_name"]
            ensembl = gene_df.iloc[0]["ensembl_id"]

            highest_fc = "NA"
            if pd.notna(summary["max_log2fc"]):
                highest_fc = f"{summary['max_log2fc']:.2f}"

            lowest_p = "NA"
            if pd.notna(summary["min_padj"]):
                lowest_p = f"{summary['min_padj']:.2e}"

            hub_number = len(hub_df)

            go_count = int(go_count_df.iloc[0]["go_terms"])
            kegg_count = int(kegg_count_df.iloc[0]["kegg_terms"])
            gsea_count = int(gsea_count_df.iloc[0]["gsea_terms"])
            dataset_count = int(summary["n_datasets"])

            
            st.markdown(f"""

            <style>

            .summary-box{{
            background:#F8FAFF;
            padding:25px;
            border-radius:15px;
            border-left:8px solid #2563EB;
            margin-bottom:20px;
            }}

            .cards{{
            display:grid;
            grid-template-columns:repeat(3,1fr);
            gap:15px;
            margin-top:20px;
            margin-bottom:20px;
            }}

            .card{{
            padding:18px;
            border-radius:15px;
            color:white;
            text-align:center;
            box-shadow:0 4px 10px rgba(0,0,0,0.15);
            }}

            .blue{{background:#2563EB;}}
            .green{{background:#ca8a04;}}
            .purple{{background:#c026d3;}}
            .orange{{background:#f472b6;}}
            .red{{background:#DC2626;}}
            .teal{{background:#84cc16;}}
            .yellow{{background:#e5ff04;}}

            .card h4{{
            margin:0;
            font-size:17px;
            }}

            .card h2{{
            margin-top:12px;
            margin-bottom:5px;
            font-size:30px;
            }}

            </style>

            <div class="summary-box">

            <h2 style="color:#1E3A8A;">
            🧬 {gene.upper()}
            </h2>

            <h4 style="color:#555;">
            {gene_name}
            </h4>

            <b>Gene ID:</b> {gene_id}<br>
            <b>Ensembl:</b> {ensembl}

            <div class="cards">

            <div class="card blue">
            <h4>Differential Expression</h4>
            <h2>{dataset_count}</h2>
            Datasets
            </div>

            <div class="card green">
            <h4>GO Terms</h4>
            <h2>{go_count}</h2>
            Enriched
            </div>

            <div class="card purple">
            <h4>KEGG Pathways</h4>
            <h2>{kegg_count}</h2>
            Enriched
            </div>

            <div class="card yellow">
            <h4>GSEA</h4>
            <h2>{gsea_count}</h2>
            Enriched
            </div>

            <div class="card orange">
            <h4>Highest |log₂FC|</h4>
            <h2>{highest_fc}</h2>
            </div>

            <div class="card red">
            <h4>Lowest adj. p</h4>
            <h2>{lowest_p}</h2>
            </div>

            <div class="card teal">
            <h4>Hub Datasets</h4>
            <h2>{hub_number}</h2>
            Datasets
            </div>

            </div>

            
            </div>

            """, unsafe_allow_html=True)

            st.divider()
            # ==========================================
            # Hub Gene Status
            # ==========================================

            st.subheader("⭐ Hub Gene Status")

            if len(hub_df) > 0:

                cols = st.columns(min(4, len(hub_df)))

                for i, country in enumerate(hub_df["country"]):

                    cols[i % 4].success(country)

            else:

                st.info("This gene is not a hub gene in any dataset.")

            # ==========================================
            # Gene Information
            # ==========================================

            st.subheader("Gene Information")

            left,right = st.columns(2)

            with left:

                st.write(f"**Gene Symbol:** {gene.upper()}")
                st.write(f"**Gene Name:** {gene_name}")

            with right:

                st.write(f"**Gene ID:** {gene_id}")
                st.write(f"**Ensembl ID:** {ensembl}")

            st.subheader("Gene Information")
            st.dataframe(gene_df)

            # ==========================================
            # Differential Expression
            # ==========================================

            st.subheader("Differential Expression")

            de_query = f"""
            SELECT
                dataset_id,
                comparison,
                log2fc,
                pvalue,
                padj,
                direction
            FROM de_results
            WHERE gene_id = {gene_id}
            ORDER BY dataset_id, comparison;
            """

            de_df = pd.read_sql(de_query, engine)
            if not de_df.empty:

                de_df = pd.read_sql(de_query, engine)



                # ====================================================
                # Get dataset_id -> country mapping
                # ====================================================
                dataset_info = pd.read_sql("""
                    SELECT dataset_id, country
                    FROM datasets
                    ORDER BY dataset_id
                """, engine)

                summary = de_df.merge(
                    dataset_info,
                    on="dataset_id",
                    how="left"
                )

                # ====================================================
                # Expression Summary
                # ====================================================
                st.subheader("Expression Summary")

                summary = summary.sort_values("dataset_id")

                cols = st.columns(len(summary))

                for col, (_, row) in zip(cols, summary.iterrows()):

                    if row["direction"].lower() == "up":
                        arrow = "⬆️"
                        color = "#2E8B57"        # green
                        status = "Upregulated"

                    else:
                        arrow = "⬇️"
                        color = "#D62728"        # red
                        status = "Downregulated"

                    col.markdown(
                        f"""
                        <div style="
                            border-radius:12px;
                            padding:15px;
                            background:#F8F9FA;
                            border:1px solid #DDDDDD;
                            text-align:center;
                            min-height:170px;
                        ">

                        <h4 style="margin-bottom:8px;">
                            {row['country']}
                        </h4>

                        <div style="
                            font-size:38px;
                            color:{color};
                        ">
                            {arrow}
                        </div>

                        <div style="
                            color:{color};
                            font-weight:bold;
                            font-size:18px;
                            margin-top:5px;
                        ">
                            {status}
                        </div>

                        <div style="
                            margin-top:10px;
                            color:#555;
                            font-size:15px;
                        ">
                            log₂FC = {row['log2fc']:.2f}
                        </div>

                        <div style="
                            color:#555;
                            font-size:14px;
                        ">
                            adj. p = {row['padj']:.2e}
                        </div>

                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                st.markdown("---")

                # ====================================================
                # Existing Dataset Selector
                # ====================================================

                available_datasets = sorted(de_df["dataset_id"].unique())

                selected_dataset_id = st.selectbox(
                    "Choose Dataset",
                    available_datasets
                )

                de_df = de_df[
                    de_df["dataset_id"] == selected_dataset_id
                ]

                st.dataframe(de_df)
                        
            # ==========================================
            # Volcano Plot (Original Figure)
            # ==========================================

            comparison_df = (
                de_df[["comparison"]]
                .drop_duplicates()
                .sort_values("comparison")
            )
            
            if not comparison_df.empty:

                st.subheader("Volcano Plot")

                comparison = st.selectbox(
                    "Choose Comparison",
                    comparison_df["comparison"]
                )

                volcano_query = f"""
                SELECT file_path
                FROM plots
                WHERE dataset_id = {selected_dataset_id}
                AND comparison = '{comparison}'
                AND plot_type = 'Volcano Plot'
                LIMIT 1;
                """

                volcano_df = pd.read_sql(volcano_query, engine)

                if not volcano_df.empty:

                    image_path = volcano_df.iloc[0]["file_path"]

                    try:
                        plot_image = load_drive_plot(image_path)
                        st.image(
                            plot_image,
                            caption=f"{comparison} Volcano Plot",
                            use_container_width=True)
                    except Exception as e:
                        st.error(f"Could not load plot from Google Drive: {e}")

            # ==========================================
            # WGCNA Module Membership
            # ==========================================

            module_query = f"""
            SELECT
                d.country,
                m.module_name,
                gm.is_hub
            FROM gene_modules gm

            JOIN modules m
                ON gm.module_id = m.module_id
                AND gm.dataset_id = m.dataset_id

            JOIN datasets d
                ON gm.dataset_id = d.dataset_id

            WHERE gm.gene_id = {gene_id}

            ORDER BY
                d.country,
                m.module_name;
            """

            module_df = pd.read_sql(module_query, engine)

            st.subheader("WGCNA Module Membership")

            if len(module_df):

                st.dataframe(module_df)

            else:

                st.info("No module information available.")

            
            # ==========================================
            # GO Terms
            # ==========================================

            st.subheader("GO Terms")

            go_query = text("""
            SELECT
                gr.dataset_id,
                gr.comparison,
                gr.go_term_id,
                gt.go_term_name,
                gt.ontology,
                gr.gene_ratio,
                gr.padj

            FROM go_results gr

            JOIN go_terms gt
            ON gr.go_term_id = gt.go_term_id

            WHERE gr.gene_list ILIKE :gene

            ORDER BY gr.padj

            LIMIT 20
            """)

            with engine.connect() as conn:

               go_df = pd.read_sql_query(
                    go_query,
                    conn,
                    params={
                        "gene": f"%{gene}%"
                    }
                )

            if len(go_df) > 0:

                st.dataframe(go_df)

                st.download_button(
                    "Download GO Results",
                    go_df.to_csv(index=False),
                    file_name="Gene_GO.csv",
                    mime="text/csv"
                )

            else:

                st.info("No GO enrichment records found.")
            
            # ==========================================
            # KEGG Pathways
            # ==========================================

            st.subheader("KEGG Pathways")

            kegg_query = text("""
            SELECT
                dataset_id,
                comparison,
                pathway_id,
                pathway_name,
                gene_ratio,
                padj

            FROM kegg_results

            WHERE gene_list ILIKE :gene

            ORDER BY padj

            LIMIT 20
            """)

            with engine.connect() as conn:

                kegg_df = pd.read_sql_query(
                    kegg_query,
                    conn,
                    params={
                        "gene": f"%{gene}%"
                    }
                )

            if len(kegg_df) > 0:

                st.dataframe(kegg_df)

                st.download_button(
                    "Download KEGG Results",
                    kegg_df.to_csv(index=False),
                    file_name="Gene_KEGG.csv",
                    mime="text/csv"
                )

            else:

                st.info("No KEGG enrichment records found.")

            # ==========================================
            # Gene Set Enrichment Analysis (GSEA)
            # ==========================================

            st.subheader("Gene Set Enrichment Analysis (GSEA)")

            gsea_query = text("""
            SELECT
                dataset_id,
                comparison,
                pathway_id,
                pathway_name,
                set_size,
                enrichment_score,
                nes,
                pvalue,
                padj,
                qvalue,
                core_enrichment
            FROM gsea_results
            WHERE
                '/' || UPPER(core_enrichment) || '/'
                LIKE
                '%/' || UPPER(:gene) || '/%'
            ORDER BY
                padj,
                nes DESC
            """)

            with engine.connect() as conn:

                gsea_df = pd.read_sql_query(
                    gsea_query,
                    conn,
                    params={
                        "gene": gene
                    }
                )

            if not gsea_df.empty:

                st.success(
                    f"Found {len(gsea_df)} enriched GSEA pathway(s) containing {gene.upper()}."
                )

                # ======================================
                # Summary Table
                # ======================================

                display_df = gsea_df[
                    [
                        "dataset_id",
                        "comparison",
                        "pathway_name",
                        "nes",
                        "padj",
                        "qvalue"
                    ]
                ]

                st.dataframe(
                    display_df,
                    use_container_width=True
                )

                # ======================================
                # Download Button
                # ======================================

                st.download_button(
                    label="Download GSEA Results",
                    data=display_df.to_csv(index=False),
                    file_name=f"{gene.upper()}_GSEA.csv",
                    mime="text/csv"
                )

                # ======================================
                # Detailed Pathways
                # ======================================

                st.markdown("## Core Enrichment Genes")

                st.caption(
                    "Genes highlighted in red correspond to the queried gene."
                )

                for _, row in gsea_df.iterrows():

                    with st.expander(
                        f"{row['pathway_name']} ({row['comparison']})"
                    ):

                        genes = row["core_enrichment"].split("/")

                        highlighted = []

                        for g in genes:

                            if g.upper() == gene.upper():

                                highlighted.append(
                                    f"<span style='color:red;font-weight:bold'>{g}</span>"
                                )

                            else:

                                highlighted.append(g)

                        st.markdown(
                            ", ".join(highlighted),
                            unsafe_allow_html=True
                        )

                        st.markdown("---")

                        c1, c2, c3, c4 = st.columns(4)

                        with c1:
                            st.metric(
                                "NES",
                                f"{row['nes']:.3f}"
                            )

                        with c2:
                            st.metric(
                                "Enrichment Score",
                                f"{row['enrichment_score']:.3f}"
                            )

                        with c3:
                            st.metric(
                                "Adjusted p",
                                f"{row['padj']:.2e}"
                            )

                        with c4:
                            st.metric(
                                "Gene Set Size",
                                int(row["set_size"])
                            )

            else:

                st.info(
                    f"No GSEA pathways contain {gene.upper()} as a core enrichment gene."
                )
# ==========================
# PAGE 2: DATASET EXPLORER
# ==========================

if page == "Dataset Explorer":

    st.title("Dataset Explorer")

    dataset_query = """
    SELECT
        dataset_id,
        country,
        continent,
        tissue
    FROM datasets
    ORDER BY country
    """

    dataset_df = pd.read_sql(dataset_query, engine)

    st.subheader("Available Datasets")
    st.dataframe(dataset_df)

    st.subheader("Select Dataset")

    selected_country = st.selectbox(
        "Choose Country",
        dataset_df["country"]
    )

    selected_dataset_id = int(dataset_df[
        dataset_df["country"] == selected_country
    ]["dataset_id"].values[0]
    )
    st.success(
        f"Dataset ID: {selected_dataset_id}"
    )

    summary_query = f"""
    SELECT
        d.dataset_id,
        d.name,
        d.country,
        d.continent,
        d.tissue,
        d.organism,
        d.geo_accession,
        d.sequencing_platform,

        COUNT(s.sample_id) AS total_samples,

        COUNT(*) FILTER (WHERE s.severity='Healthy') AS healthy,
        COUNT(*) FILTER (WHERE s.severity='Asymptomatic') AS asymptomatic,
        COUNT(*) FILTER (WHERE s.severity='Mild') AS mild,
        COUNT(*) FILTER (WHERE s.severity='Moderate') AS moderate,
        COUNT(*) FILTER (WHERE s.severity='Severe') AS severe

    FROM datasets d

    LEFT JOIN samples s
    ON d.dataset_id=s.dataset_id

    WHERE d.dataset_id={selected_dataset_id}

    GROUP BY
    d.dataset_id,
    d.name,
    d.country,
    d.continent,
    d.tissue,
    d.organism,
    d.geo_accession,
    d.sequencing_platform;
    """

    summary_df = pd.read_sql(summary_query, engine)

    summary = summary_df.iloc[0]


    st.subheader("📋 Dataset Summary")

    # ===========================================
    # Dataset Information (Two Columns)
    # ===========================================

    left, right = st.columns(2)

    with left:
        st.markdown(f"**Dataset Name:** {summary['name']}")
        st.markdown(f"**Country:** {summary['country']}")
        st.markdown(f"**Continent:** {summary['continent']}")
        st.markdown(f"**Tissue:** {summary['tissue']}")

    with right:
        st.markdown(f"**Sequencing Platform:** {summary['sequencing_platform']}")
        st.markdown(f"**GEO Accession:** {summary['geo_accession']}")

    st.divider()

    # ===========================================
    # Sample Summary Cards
    # ===========================================

    st.subheader("Sample Distribution")

    c1, c2, c3, c4, c5, c6 = st.columns(6)

    c1.metric("Total", int(summary["total_samples"]))
    c2.metric("Healthy", int(summary["healthy"]))
    c3.metric("Asymptomatic", int(summary["asymptomatic"]))
    c4.metric("Mild", int(summary["mild"]))
    c5.metric("Moderate", int(summary["moderate"]))
    c6.metric("Severe", int(summary["severe"]))

    st.divider()

    # ===========================================
    # Pie Chart
    # ===========================================

    pie_df = pd.DataFrame({

        "Condition":[
            "Healthy",
            "Asymptomatic",
            "Mild",
            "Moderate",
            "Severe"
        ],

        "Samples":[
            summary["healthy"],
            summary["asymptomatic"],
            summary["mild"],
            summary["moderate"],
            summary["severe"]
        ]
    })

    fig = px.pie(
        pie_df,
        names="Condition",
        values="Samples",
        title="Disease Severity Distribution"
    )

    fig.update_traces(textposition="inside", textinfo="percent+label")

    st.plotly_chart(
        fig,
        use_container_width=True
    )
    
    st.subheader("Available Analyses")

    analysis_options = [
        "Differential Expression",
        "WGCNA Modules"
    ]

    analysis = st.selectbox(
        "Choose Analysis",
        analysis_options
    )

    st.info(f"Selected: {analysis}")
    
    if analysis == "WGCNA Modules":

        module_query = f"""
        SELECT DISTINCT module_name
        FROM modules
        WHERE dataset_id = {selected_dataset_id}
        ORDER BY module_name
        """

        module_df = pd.read_sql(module_query, engine)

        st.subheader("Select Module")

        selected_module = st.selectbox(
            "Choose Module",
            module_df["module_name"]
        )

        st.success(
            f"Selected Module: {selected_module}"
        )

        genes_query = f"""
        SELECT
            g.gene_symbol,
            g.gene_name,
            gm.is_hub
        FROM gene_modules gm
        JOIN genes g
            ON gm.gene_id = g.gene_id
        JOIN modules m
            ON gm.module_id = m.module_id
            AND gm.dataset_id = m.dataset_id
            WHERE gm.dataset_id = {selected_dataset_id}
            AND m.module_name = '{selected_module}'
        """

        genes_df = pd.read_sql(genes_query, engine)

        st.subheader("Genes in Module")

        st.dataframe(genes_df)
    
        hub_df = genes_df[genes_df["is_hub"] == True]

        st.subheader("Hub Genes")

        st.dataframe(hub_df)
    

        go_query = f"""
        SELECT
            go_term_id,
            pathway_name,
            gene_count,
            padj
        FROM go_results
        WHERE dataset_id = {selected_dataset_id}
        AND module_name = '{selected_module}'
        ORDER BY padj
        """

        go_df = pd.read_sql(go_query, engine)

        # Show only top 20 on screen
        st.subheader("GO Enrichment (Top 20)")

        go_query = f"""
        SELECT
            gr.go_term_id,
            gt.go_term_name,
            gr.gene_count,
            gr.padj
        FROM go_results gr
        LEFT JOIN go_terms gt
            ON gr.go_term_id = gt.go_term_id
        WHERE gr.dataset_id = {selected_dataset_id}
        AND LOWER(gr.module_name) = LOWER('{selected_module}')
        ORDER BY gr.padj
        LIMIT 20
        """

        go_df = pd.read_sql(go_query, engine)

        st.dataframe(go_df)

        st.download_button(
            label="Download Full GO Results",
            data=go_df.to_csv(index=False),
            file_name="GO_results.csv",
            mime="text/csv"
        )

        # ==========================
        # KEGG Enrichment
        # ==========================

        st.subheader("KEGG Enrichment (Top 20)")

        kegg_query = f"""
        SELECT
            pathway_id,
            pathway_name,
            gene_count,
            padj
        FROM kegg_results
        WHERE dataset_id = {selected_dataset_id}
        AND LOWER(module_name) = LOWER('{selected_module}')
        ORDER BY padj
        LIMIT 20
        """

        kegg_df = pd.read_sql(kegg_query, engine)

        st.dataframe(kegg_df)

        st.download_button(
            label="Download Full KEGG Results",
            data=kegg_df.to_csv(index=False),
            file_name="KEGG_results.csv",
            mime="text/csv"
            )

        # ==========================================
        # WGCNA Plots
        # ==========================================
        st.subheader("WGCNA Overview Plots")

        with engine.connect() as conn:

            overview_df = pd.read_sql_query(
                text("""
                SELECT
                    plot_type,
                    file_path,
                    description
                FROM plots
                WHERE dataset_id = :dataset_id
                AND analysis_type ILIKE '%WGCNA%'
                AND module IS NULL
                ORDER BY plot_type
                """),
                conn,
                params={
                    "dataset_id": int(selected_dataset_id)
                }
            )

        if len(overview_df) > 0:

            for _, row in overview_df.iterrows():

                st.markdown(f"### {row['plot_type']}")

                try:
                    plot_image = load_drive_plot(row["file_path"])
                    st.image(plot_image,use_container_width=True)
                except Exception as e:
                    st.error(f"Could not load plot from Google Drive: {e}")

                if pd.notna(row["description"]):
                    st.write(row["description"])

                st.markdown("---")
        st.subheader(f"{selected_module} Module Plots")
        with engine.connect() as conn:

            module_plot_df = pd.read_sql_query(
              text("""
              SELECT
                  plot_type,
                  file_path,
                  description
              FROM plots
              WHERE dataset_id = :dataset_id
              AND LOWER(module) = LOWER(:module_name)
              ORDER BY plot_type
              """),
              conn,
              params={
                  "dataset_id": int(selected_dataset_id),
                  "module_name": str(selected_module)
              }
            )

            if len(module_plot_df) > 0:

                for _, row in module_plot_df.iterrows():

                    st.markdown(f"### {row['plot_type']}")

                    try:
                        plot_image = load_drive_plot(row["file_path"])
                        st.image(plot_image,use_container_width=True)
                    except Exception as e:
                        st.error(f"Could not load plot from Google Drive: {e}")

                    if pd.notna(row["description"]):
                        st.write(row["description"])

                    st.markdown("---")

            else:

                st.info("No plots available for this module.")
                
    if analysis == "Differential Expression":

        comparison_query = f"""
        SELECT DISTINCT comparison
        FROM de_results
        WHERE dataset_id = {selected_dataset_id}
        ORDER BY comparison
        """

        comparison_df = pd.read_sql(comparison_query, engine)

        st.subheader("Select Comparison")

        selected_comparison = st.selectbox(
            "Choose Comparison",
           comparison_df["comparison"]
        )

        st.success(
            f"Selected comparison: {selected_comparison}"
        )
        de_query = f"""
        SELECT
            g.gene_symbol,
            g.gene_name,
            d.log2fc,
            d.pvalue,
            d.padj,
            d.direction
        FROM de_results d
        JOIN genes g
        ON d.gene_id = g.gene_id
        WHERE d.dataset_id = {selected_dataset_id}
        AND d.comparison = '{selected_comparison}'
        ORDER BY d.padj ASC, ABS(d.log2fc) DESC
        """
        de_df = pd.read_sql(de_query, engine)

        st.subheader("Differential Expression Results")

        st.dataframe(de_df)
        st.download_button(
            label="Download DE Results",
            data=de_df.to_csv(index=False),
            file_name="DE_results.csv",
            mime="text/csv"
        )
        # ==========================================
        # Differential Expression Plots
        # ==========================================

        st.subheader("Differential Expression Plots")

        with engine.connect() as conn:

            de_plot_df = pd.read_sql_query(
                text("""
                SELECT
                    plot_type,
                    file_path,
                    description
                FROM plots
                WHERE dataset_id = :dataset_id
                AND analysis_type = 'Differential Expression Analysis'
                AND comparison = :comparison
                ORDER BY plot_type
                """),
                conn,
                params={
                    "dataset_id": int(selected_dataset_id),
                    "comparison": str(selected_comparison)
                }
            )

        if len(de_plot_df) > 0:

            for _, row in de_plot_df.iterrows():

                st.markdown(f"### {row['plot_type']}")

                try:
                    plot_image = load_drive_plot(row["file_path"])
                    st.image(plot_image,use_container_width=True)
                except Exception as e:
                    st.error(f"Could not load plot from Google Drive: {e}")

                if pd.notna(row["description"]):
                    st.write(row["description"])

                st.markdown("---")

        else:

            st.info("No plots available for this comparison.")
        #KEGG TABLES
        st.subheader("KEGG Enrichment")
        kegg_query = f"""
        SELECT
            pathway_id,
            pathway_name,
            gene_count,
            gene_ratio,
            pvalue,
            padj
        FROM kegg_results
        WHERE dataset_id = {selected_dataset_id}
        AND comparison = '{selected_comparison}'
        AND analysis_type = 'Differential Expression Analysis'
        ORDER BY padj
        LIMIT 20
        """
        kegg_df = pd.read_sql(kegg_query, engine)

        st.dataframe(kegg_df)
        st.download_button(
        "Download KEGG Results",
            data=kegg_df.to_csv(index=False),
            file_name="DE_KEGG.csv",
            mime="text/csv"
        )
        # ==========================================
        # KEGG Enrichment Plots
        # ==========================================

        st.subheader("KEGG Enrichment Plots")

        with engine.connect() as conn:

            kegg_plot_df = pd.read_sql_query(
                text("""
                SELECT
                    plot_type,
                    file_path,
                    description
                FROM plots
                WHERE dataset_id = :dataset_id
                AND comparison = :comparison
                AND analysis_type = 'KEGG Pathway enrichment Analysis'
                ORDER BY plot_type
                """),
                conn,
                params={
                    "dataset_id": int(selected_dataset_id),
                    "comparison": str(selected_comparison)
                }
            )

        if len(kegg_plot_df) > 0:

            for _, row in kegg_plot_df.iterrows():

                st.markdown(f"### {row['plot_type']}")

                try:
                    img = load_drive_plot(row["file_path"])

                    # Resize while keeping aspect ratio
                    img.thumbnail((2000, 2000))

                    st.image(img,use_container_width=True)

                except Exception as e:
                    st.error(f"Could not load plot from Google Drive: {e}")
        #GO enrichment
        st.subheader("GO Enrichment")

        go_query = f"""
        SELECT
            gr.go_term_id,
            gr.pathway_name,
            gt.ontology,
            gr.gene_count,
            gr.gene_ratio,
            gr.pvalue,
            gr.padj
        FROM go_results gr
        JOIN go_terms gt
        ON gr.go_term_id = gt.go_term_id
        WHERE gr.dataset_id = {selected_dataset_id}
        AND gr.comparison = '{selected_comparison}'
        ORDER BY gr.padj
        LIMIT 20
        """

        go_df = pd.read_sql(go_query, engine)

        st.dataframe(go_df)

        st.download_button(
            "Download GO Results",
            data=go_df.to_csv(index=False),
            file_name="DE_GO.csv",
            mime="text/csv"
        )

        # ==========================================
        # GO Enrichment Plots
        # ==========================================

        st.subheader("GO Enrichment Plots")

        with engine.connect() as conn:

            go_plot_df = pd.read_sql_query(
                text("""
                SELECT
                    plot_type,
                    file_path,
                    description
                FROM plots
                WHERE dataset_id = :dataset_id
                  AND comparison = :comparison
                  AND analysis_type = 'Gene Ontology Enrichment Analysis'
                ORDER BY plot_type
                """),
                conn,
                params={
                    "dataset_id": int(selected_dataset_id),
                    "comparison": str(selected_comparison)
                }
            )

        if len(go_plot_df) > 0:

            for _, row in go_plot_df.iterrows():

                st.markdown(f"### {row['plot_type']}")
                try:
                    img = load_drive_plot(row["file_path"])
                    img.thumbnail((2000, 2000))

                    st.image(img,use_container_width=True)

                except Exception as e:
                    st.error(f"Could not load plot from Google Drive: {e}")

                if pd.notna(row["description"]):
                    st.write(row["description"])

                st.markdown("---")

        else:

            st.info("No GO enrichment plots available for this comparison.")
        # ==========================================
        # GSEA Plots
        # ==========================================

        st.subheader("Gene Set Enrichment Analysis (GSEA) Plots")

        with engine.connect() as conn:

            gsea_plot_df = pd.read_sql_query(
                text("""
                SELECT
                    plot_type,
                    file_path,
                    description
                FROM plots
                WHERE dataset_id = :dataset_id
                  AND comparison = :comparison
                  AND analysis_type = 'Gene Set Enrichment Analysis (GSEA)'
                ORDER BY plot_type
                """),
                conn,
                params={
                    "dataset_id": int(selected_dataset_id),
                    "comparison": str(selected_comparison)
                }
            )

        if len(gsea_plot_df) > 0:

            for _, row in gsea_plot_df.iterrows():

                st.markdown(f"### {row['plot_type']}")

                try:
                    img = load_drive_plot(row["file_path"])
                    img.thumbnail((2000, 2000))

                    st.image(img,use_container_width=True)

                except Exception as e:
                    st.error(f"Could not load plot from Google Drive: {e}")

                if pd.notna(row["description"]):
                    st.write(row["description"])

                st.markdown("---")

        else:

            st.info("No GSEA plots available for this comparison.")

        # ==========================================
        # GSEA TABLES
        # ==========================================
        st.subheader("GSEA Enrichment")

        gsea_query = f"""
        SELECT
            pathway_id,
            pathway_name,
            set_size,
            enrichment_score,
            nes,
            pvalue,
            padj,
            qvalue
        FROM gsea_results
        WHERE dataset_id = {selected_dataset_id}
        AND comparison = '{selected_comparison}'
        ORDER BY padj
        LIMIT 20
        """

        gsea_df = pd.read_sql(gsea_query, engine)

        if not gsea_df.empty:

            st.dataframe(
                gsea_df,
                use_container_width=True
            )

            st.download_button(
                "Download GSEA Results",
                gsea_df.to_csv(index=False),
                file_name="gsea_results.csv",
                mime="text/csv"
            )

        else:

            st.info("No GSEA enrichment available.")

# ==========================
# PAGE 3: AI ASSISTANT
# ==========================

if page == "AI Assistant":

    st.title("🤖 AI-Powered Transcriptomics Assistant")

    st.write(
        "Ask questions about genes, differential expression, "
        "GO, KEGG, GSEA, WGCNA modules, datasets, and other "
        "information available in the COVID-19 Transcriptomics Database."
    )

    # ==========================================
    # Initialize conversation memory
    # ==========================================

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    if "pending_question" not in st.session_state:
        st.session_state.pending_question = None

    if "last_gene" not in st.session_state:
        st.session_state.last_gene = None

    # ==========================================
    # Clear Chat button
    # ==========================================

    if st.button("🗑️ Clear Chat"):
        st.session_state.chat_messages = []
        st.session_state.pending_question = None
        st.session_state.last_gene = None
        st.rerun()

    # ==========================================
    # Display previous conversation
    # ==========================================

    for message in st.session_state.chat_messages:

        with st.chat_message(message["role"]):
            st.write(message["content"])

    # ==========================================
    # Chat input
    # ==========================================

    question = st.chat_input(
        "Ask a question about the database..."
    )

    if question:

        # ------------------------------------------
        # Display user message
        # ------------------------------------------

        st.chat_message("user").write(question)

        st.session_state.chat_messages.append(
            {
                "role": "user",
                "content": question
            }
        )

        # ==========================================
    # Handle clarification follow-up
    # ==========================================

    if st.session_state.pending_question is not None:

        original_question = st.session_state.pending_question
        answer_type = question.strip().lower()

        # ------------------------------------------
        # Try to recover the gene from the original
        # pathway question
        # ------------------------------------------

        import re

        gene_match = re.search(
            r"associated with\s+([A-Za-z0-9._-]+)\??$",
            original_question.strip(),
            re.IGNORECASE
        )

        if gene_match:
            gene_symbol = gene_match.group(1)
            st.session_state.last_gene = gene_symbol
        else:
            gene_symbol = st.session_state.last_gene

        # ------------------------------------------
        # Build the actual database question
        # using the remembered gene
        # ------------------------------------------

        if answer_type in ["go", "gene ontology"] and gene_symbol:

            new_question = (
                f"What GO terms are associated with {gene_symbol}?"
            )

        elif answer_type == "kegg" and gene_symbol:

            new_question = (
                f"What KEGG pathways are associated with {gene_symbol}?"
            )

        elif answer_type == "gsea" and gene_symbol:

            new_question = (
                f"What GSEA pathways contain {gene_symbol}?"
            )

        else:

            new_question = question

        # Clarification has now been resolved
        st.session_state.pending_question = None

    else:

        new_question = question
        
        # ------------------------------------------
        # Generate answer
        # ------------------------------------------

        with st.chat_message("assistant"):
            with st.spinner("Analyzing database..."):
                chatbot_result = chatbot(new_question,show_debug=True)

        # ------------------------------------------
        # Handle chatbot response
        # ------------------------------------------

        if isinstance(chatbot_result, dict):
            answer = chatbot_result.get("answer", "")
            database_result = chatbot_result.get("database_result")
            plan = chatbot_result.get("plan", {})

        else:
            # Some chatbot responses are returned directly as text
            answer = str(chatbot_result)
            database_result = None
            plan = {}
        # ------------------------------------------
        # Display natural-language answer
        # ------------------------------------------

        st.write(answer)

        # ------------------------------------------
        # Display database results
        # ------------------------------------------

        if isinstance(database_result, pd.DataFrame):
            if not database_result.empty:
                result_count = len(database_result)

                st.markdown("### 📊 Database Results")

                record_label = "record" if result_count == 1 else "records"
                st.caption(
                    f"{result_count:,} {record_label} retrieved from the database."
                    )

                # ------------------------------------------
                # Display complete results when manageable
                # ------------------------------------------

                if result_count <= 5000:
                    st.dataframe(
                        database_result,
                        width="stretch",
                        height=min(500, 35 * (result_count + 1) + 5),
                        hide_index=True
                    )

                # ------------------------------------------
                # Protect Streamlit from very large results
                # ------------------------------------------

                else:

                    st.warning(
                        f"This query returned {result_count:,} records. "
                        "The complete table is not displayed here to avoid "
                        "excessive processing. You can download the complete "
                        "results below."
                        )

                    # Show a manageable preview
                    st.dataframe(
                        database_result.head(100),
                        use_container_width=True,
                        height=500
                        )

                # ------------------------------------------
                # Download complete results
                # ------------------------------------------

                st.download_button(
                    label="⬇️ Download Complete Results",
                    data=database_result.to_csv(index=False),
                    file_name="chatbot_database_results.csv",
                    mime="text/csv"
                )

        # ------------------------------------------
        # Save assistant response
        # ------------------------------------------

        st.session_state.chat_messages.append(
            {"role": "assistant","content": answer}
            )
