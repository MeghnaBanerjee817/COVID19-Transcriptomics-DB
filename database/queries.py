"""
Reusable SQL query functions for the COVID-19 Transcriptomics Database.

All Streamlit pages and the chatbot should access PostgreSQL
through these functions only.
"""

from database.db import fetch_dataframe


# ==========================================================
# DATABASE
# ==========================================================

def get_database_statistics():
    """
    Return overall database statistics.
    """

    query = """
    SELECT
        (SELECT COUNT(*) FROM datasets) AS datasets,
        (SELECT COUNT(*) FROM genes) AS genes,
        (SELECT COUNT(*) FROM samples) AS samples,
        (SELECT COUNT(*) FROM de_results) AS de_results,
        (SELECT COUNT(*) FROM modules) AS modules,
        (SELECT COUNT(*) FROM gene_modules) AS gene_modules,
        (SELECT COUNT(*) FROM go_results) AS go_results,
        (SELECT COUNT(*) FROM kegg_results) AS kegg_results,
        (SELECT COUNT(*) FROM gsea_results) AS gsea_results,
        (SELECT COUNT(*) FROM plots) AS plots;
    """

    return fetch_dataframe(query)

# ==========================================================
# DATASETS
# ==========================================================

def get_all_datasets():

    query = """
    SELECT *
    FROM datasets
    ORDER BY dataset_id;
    """

    return fetch_dataframe(query)


def get_dataset(dataset_id):

    query = """
    SELECT *
    FROM datasets
    WHERE dataset_id = :dataset_id;
    """

    return fetch_dataframe(
        query,
        {"dataset_id": dataset_id}
    )


def search_dataset(keyword):

    query = """
    SELECT *
    FROM datasets
    WHERE
        LOWER(country) LIKE LOWER(:keyword)
        OR
        LOWER(name) LIKE LOWER(:keyword)
    ORDER BY dataset_id;
    """

    return fetch_dataframe(
        query,
        {"keyword": f"%{keyword}%"}
    )
# ==========================================================
# SAMPLES
# ==========================================================

def get_all_samples():

    query = """
    SELECT *
    FROM samples
    ORDER BY sample_id;
    """

    return fetch_dataframe(query)


def get_sample(sample_id):

    query = """
    SELECT *
    FROM samples
    WHERE sample_id = :sample_id;
    """

    return fetch_dataframe(
        query,
        {"sample_id": sample_id}
    )


def get_samples(dataset_id):

    query = """
    SELECT *
    FROM samples
    WHERE dataset_id = :dataset_id
    ORDER BY sample_id;
    """

    return fetch_dataframe(
        query,
        {"dataset_id": dataset_id}
    )


def get_samples_by_condition(dataset_id, condition):

    query = """
    SELECT *
    FROM samples
    WHERE
        dataset_id = :dataset_id
        AND LOWER(severity) = LOWER(:condition)
    ORDER BY sample_id;
    """

    return fetch_dataframe(
        query,
        {
            "dataset_id": dataset_id,
            "condition": condition
        }
    )


def get_sample_count(dataset_id):

    query = """
    SELECT COUNT(*) AS total_samples
    FROM samples
    WHERE dataset_id = :dataset_id;
    """

    return fetch_dataframe(
        query,
        {"dataset_id": dataset_id}
    )
# ==========================================================
# GENES
# ==========================================================

def get_all_genes():

    query = """
    SELECT *
    FROM genes
    ORDER BY gene_symbol;
    """

    return fetch_dataframe(query)


def get_gene_by_id(gene_id):

    query = """
    SELECT *
    FROM genes
    WHERE gene_id = :gene_id;
    """

    return fetch_dataframe(
        query,
        {"gene_id": gene_id}
    )


def get_gene_by_symbol(symbol):

    query = """
    SELECT *
    FROM genes
    WHERE LOWER(gene_symbol) = LOWER(:symbol);
    """

    return fetch_dataframe(
        query,
        {"symbol": symbol}
    )


def get_gene_by_ensembl(ensembl):

    query = """
    SELECT *
    FROM genes
    WHERE ensembl_id = :ensembl;
    """

    return fetch_dataframe(
        query,
        {"ensembl": ensembl}
    )


def search_gene(keyword):

    query = """
    SELECT *
    FROM genes
    WHERE
        LOWER(gene_symbol) LIKE LOWER(:keyword)
        OR
        LOWER(ensembl_id) LIKE LOWER(:keyword)
    ORDER BY gene_symbol
    LIMIT 50;
    """

    return fetch_dataframe(
        query,
        {"keyword": f"%{keyword}%"}
    )
# ==========================================================
# GENE INFORMATION
# ==========================================================

def get_gene_by_name(gene_name):

    query = """
    SELECT *
    FROM genes
    WHERE LOWER(gene_name)=LOWER(:gene_name);
    """

    return fetch_dataframe(
        query,
        {"gene_name": gene_name}
    )


def get_gene_annotation(gene_id):

    query = """
    SELECT
        gene_id,
        gene_symbol,
        gene_name,
        ensembl_id
    FROM genes
    WHERE gene_id=:gene_id;
    """

    return fetch_dataframe(
        query,
        {"gene_id": gene_id}
    )


def get_gene_name(gene_id):

    query = """
    SELECT gene_name
    FROM genes
    WHERE gene_id=:gene_id;
    """

    return fetch_dataframe(
        query,
        {"gene_id": gene_id}
    )


def search_gene_name(keyword):

    query = """
    SELECT *
    FROM genes
    WHERE LOWER(gene_name)
    LIKE LOWER(:keyword)
    ORDER BY gene_symbol
    LIMIT 50;
    """

    return fetch_dataframe(
        query,
        {"keyword": f"%{keyword}%"}
    )
# ==========================================================
# DIFFERENTIAL EXPRESSION
# ==========================================================

def get_gene_deg(gene_id):

    query = """
    SELECT *
    FROM de_results
    WHERE gene_id = :gene_id
    ORDER BY dataset_id, comparison;
    """

    return fetch_dataframe(
        query,
        {"gene_id": gene_id}
    )


def get_gene_deg_by_dataset(gene_id, dataset_id):

    query = """
    SELECT *
    FROM de_results
    WHERE
        gene_id = :gene_id
        AND dataset_id = :dataset_id
    ORDER BY comparison;
    """

    return fetch_dataframe(
        query,
        {
            "gene_id": gene_id,
            "dataset_id": dataset_id
        }
    )


def get_gene_deg_by_comparison(gene_id, comparison):

    query = """
    SELECT *
    FROM de_results
    WHERE
        gene_id = :gene_id
        AND comparison = :comparison;
    """

    return fetch_dataframe(
        query,
        {
            "gene_id": gene_id,
            "comparison": comparison
        }
    )
# ==========================================================
# GENE MODULES
# ==========================================================

# ==========================================================
# GENE MODULES
# ==========================================================

def get_gene_modules(gene_id):

    query = """
    SELECT
        gm.dataset_id,
        gm.module_id,
        m.module_name,
        gm.is_hub,
        gm.kme,
        gm.kme_pvalue
    FROM gene_modules gm
    JOIN modules m
        ON gm.module_id = m.module_id
    WHERE gm.gene_id = :gene_id
    ORDER BY gm.dataset_id;
    """

    return fetch_dataframe(
        query,
        {"gene_id": gene_id}
    )


def get_gene_module_by_dataset(gene_id, dataset_id):

    query = """
    SELECT
        gm.dataset_id,
        gm.module_id,
        m.module_name,
        gm.is_hub,
        gm.kme,
        gm.kme_pvalue
    FROM gene_modules gm
    JOIN modules m
        ON gm.module_id = m.module_id
    WHERE
        gm.gene_id = :gene_id
        AND gm.dataset_id = :dataset_id;
    """

    return fetch_dataframe(
        query,
        {
            "gene_id": gene_id,
            "dataset_id": dataset_id
        }
    )
# ==========================================================
# GENE PATHWAYS
# ==========================================================

def get_gene_pathways(gene_id):

    query = """
    SELECT
        p.pathway_id,
        p.pathway_name,
        p.source,
        p.external_id
    FROM gene_pathways gp
    JOIN pathways p
        ON gp.pathway_id = p.pathway_id
    WHERE gp.gene_id = :gene_id
    ORDER BY
        p.source,
        p.pathway_name;
    """

    return fetch_dataframe(
        query,
        {"gene_id": gene_id}
    )
def get_gene_pathways_by_source(gene_id, source):

    query = """
    SELECT
        p.pathway_id,
        p.pathway_name,
        p.external_id
    FROM gene_pathways gp
    JOIN pathways p
        ON gp.pathway_id = p.pathway_id
    WHERE
        gp.gene_id = :gene_id
        AND LOWER(p.source)=LOWER(:source)
    ORDER BY p.pathway_name;
    """

    return fetch_dataframe(
        query,
        {
            "gene_id": gene_id,
            "source": source
        }
    )
def get_gene_pathways_by_symbol(symbol):

    query = """
    SELECT
        g.gene_symbol,
        p.pathway_name,
        p.source,
        p.external_id
    FROM genes g
    JOIN gene_pathways gp
        ON g.gene_id = gp.gene_id
    JOIN pathways p
        ON gp.pathway_id = p.pathway_id
    WHERE LOWER(g.gene_symbol)=LOWER(:symbol)
    ORDER BY
        p.source,
        p.pathway_name;
    """

    return fetch_dataframe(
        query,
        {"symbol": symbol}
    )
def get_gene_kegg(gene_id):

    query = """
    SELECT
        p.pathway_id,
        p.pathway_name,
        p.external_id
    FROM gene_pathways gp
    JOIN pathways p
        ON gp.pathway_id = p.pathway_id
    WHERE
        gp.gene_id = :gene_id
        AND p.source='KEGG'
    ORDER BY p.pathway_name;
    """

    return fetch_dataframe(
        query,
        {"gene_id": gene_id}
    )
# ==========================================================
# GENE GO TERMS
# ==========================================================

def get_gene_go(gene_symbol):

    query = """
    SELECT DISTINCT
        gt.go_term_id,
        gt.go_term_name,
        gt.ontology,
        gr.dataset_id,
        gr.comparison,
        gr.padj,
        gr.qvalue
    FROM go_results gr
    JOIN go_terms gt
        ON gr.go_term_id = gt.go_term_id
    WHERE
        :gene_symbol = ANY(string_to_array(gr.gene_list, '/'))
    ORDER BY
        gr.padj,
        gt.go_term_name;
    """

    return fetch_dataframe(
        query,
        {"gene_symbol": gene_symbol}
    )
def get_go_results(dataset_id):

    query = """
    SELECT
        gr.comparison,
        gr.go_term_id,
        gt.go_term_name,
        gt.ontology,
        gr.gene_count,
        gr.pvalue,
        gr.padj,
        gr.qvalue
    FROM go_results gr
    JOIN go_terms gt
        ON gr.go_term_id = gt.go_term_id
    WHERE
        gr.dataset_id = :dataset_id
    ORDER BY
        gr.comparison,
        gr.padj;
    """

    return fetch_dataframe(
        query,
        {"dataset_id": dataset_id}
    )
def get_go_by_comparison(dataset_id, comparison):

    query = """
    SELECT
        gr.go_term_id,
        gt.go_term_name,
        gt.ontology,
        gr.gene_count,
        gr.pvalue,
        gr.padj,
        gr.qvalue
    FROM go_results gr
    JOIN go_terms gt
        ON gr.go_term_id = gt.go_term_id
    WHERE
        gr.dataset_id = :dataset_id
        AND gr.comparison = :comparison
    ORDER BY
        gr.padj;
    """

    return fetch_dataframe(
        query,
        {
            "dataset_id": dataset_id,
            "comparison": comparison
        }
    )
def get_go_by_ontology(dataset_id, ontology):

    query = """
    SELECT
        gr.comparison,
        gr.go_term_id,
        gt.go_term_name,
        gr.gene_count,
        gr.padj
    FROM go_results gr
    JOIN go_terms gt
        ON gr.go_term_id = gt.go_term_id
    WHERE
        gr.dataset_id = :dataset_id
        AND gt.ontology = :ontology
    ORDER BY
        gr.padj;
    """

    return fetch_dataframe(
        query,
        {
            "dataset_id": dataset_id,
            "ontology": ontology
        }
    )
def search_go(keyword):

    query="""
    SELECT
        go_term_id,
        go_term_name,
        ontology
    FROM go_terms
    WHERE
        LOWER(go_term_name)
        LIKE LOWER(:keyword)
    ORDER BY go_term_name;
    """

    return fetch_dataframe(
        query,
        {"keyword":f"%{keyword}%"}
    )
def get_go_term(go_term_id):

    query = """
    SELECT
        gr.dataset_id,
        gr.comparison,
        gt.go_term_name,
        gt.ontology,
        gr.padj,
        gr.gene_count
    FROM go_results gr
    JOIN go_terms gt
        ON gr.go_term_id = gt.go_term_id
    WHERE
        gr.go_term_id = :go_term_id
    ORDER BY
        gr.dataset_id,
        gr.comparison;
    """

    return fetch_dataframe(
        query,
        {"go_term_id": go_term_id}
    )
def get_kegg_results(dataset_id):

    query="""
    SELECT
        comparison,
        pathway_id,
        pathway_name,
        gene_count,
        pvalue,
        padj,
        qvalue
    FROM kegg_results
    WHERE
        dataset_id=:dataset_id
    ORDER BY comparison,padj;
    """

    return fetch_dataframe(
        query,
        {"dataset_id":dataset_id}
    )
def get_kegg_by_comparison(dataset_id, comparison):

    query="""
    SELECT
        pathway_id,
        pathway_name,
        gene_count,
        pvalue,
        padj,
        qvalue
    FROM kegg_results
    WHERE
        dataset_id=:dataset_id
        AND comparison=:comparison
    ORDER BY padj;
    """

    return fetch_dataframe(
        query,
        {
            "dataset_id":dataset_id,
            "comparison":comparison
        }
    )
def search_kegg(keyword):

    query="""
    SELECT
        pathway_id,
        pathway_name,
        external_id
    FROM pathways
    WHERE
        source='KEGG'
        AND LOWER(pathway_name)
        LIKE LOWER(:keyword)
    ORDER BY pathway_name;
    """

    return fetch_dataframe(
        query,
        {"keyword":f"%{keyword}%"}
    )
def get_kegg_pathway(pathway_id):

    query = """
    SELECT
        dataset_id,
        comparison,
        pathway_id,
        pathway_name,
        gene_count,
        pvalue,
        padj,
        qvalue,
        gene_list
    FROM kegg_results
    WHERE
        pathway_id = :pathway_id
    ORDER BY
        dataset_id,
        comparison,
        padj;
    """

    return fetch_dataframe(
        query,
        {"pathway_id": pathway_id}
    )

def get_gsea_results(dataset_id):

    query="""
    SELECT
        comparison,
        pathway_id,
        pathway_name,
        nes,
        enrichment_score,
        padj,
        qvalue
    FROM gsea_results
    WHERE
        dataset_id=:dataset_id
    ORDER BY comparison,padj;
    """

    return fetch_dataframe(
        query,
        {"dataset_id":dataset_id}
    )
def get_gsea_by_comparison(dataset_id, comparison):

    query="""
    SELECT
        pathway_id,
        pathway_name,
        nes,
        enrichment_score,
        padj,
        qvalue
    FROM gsea_results
    WHERE
        dataset_id=:dataset_id
        AND comparison=:comparison
    ORDER BY padj;
    """

    return fetch_dataframe(
        query,
        {
            "dataset_id":dataset_id,
            "comparison":comparison
        }
    )
def search_gsea(keyword):

    query="""
    SELECT DISTINCT
        pathway_id,
        pathway_name
    FROM gsea_results
    WHERE
        LOWER(pathway_name)
        LIKE LOWER(:keyword)
    ORDER BY pathway_name;
    """

    return fetch_dataframe(
        query,
        {"keyword":f"%{keyword}%"}
    )
def get_gsea_pathway(pathway_id):

    query="""
    SELECT
        dataset_id,
        comparison,
        pathway_name,
        nes,
        padj
    FROM gsea_results
    WHERE
        pathway_id=:pathway_id
    ORDER BY
        dataset_id,
        comparison;
    """

    return fetch_dataframe(
        query,
        {"pathway_id":pathway_id}
    )
def get_gene_gsea(gene_symbol):

    query = """
    SELECT
        dataset_id,
        comparison,
        pathway_id,
        pathway_name,
        nes,
        enrichment_score,
        padj,
        qvalue
    FROM gsea_results
    WHERE
        '/' || UPPER(core_enrichment) || '/'
        LIKE
        '%/' || UPPER(:gene_symbol) || '/%'
    ORDER BY
        padj,
        nes DESC;
    """

    return fetch_dataframe(
        query,
        {
            "gene_symbol": gene_symbol
        }
    )

def get_gsea_core_genes(pathway_id):

    query = """
    SELECT
        pathway_name,
        comparison,
        core_enrichment
    FROM gsea_results
    WHERE
        pathway_id = :pathway_id
    ORDER BY
        comparison;
    """

    return fetch_dataframe(
        query,
        {
            "pathway_id": pathway_id
        }
    )

def get_gene_gsea_dataset(gene_symbol, dataset_id):

    query = """
    SELECT
        comparison,
        pathway_name,
        nes,
        enrichment_score,
        padj,
        qvalue
    FROM gsea_results
    WHERE
        dataset_id = :dataset_id
        AND
        '/' || UPPER(core_enrichment) || '/'
        LIKE
        '%/' || UPPER(:gene_symbol) || '/%'
    ORDER BY
        padj;
    """

    return fetch_dataframe(
        query,
        {
            "gene_symbol": gene_symbol,
            "dataset_id": dataset_id
        }
    )

def get_gene_gsea_comparison(gene_symbol, comparison):

    query = """
    SELECT
        dataset_id,
        pathway_name,
        nes,
        enrichment_score,
        padj,
        qvalue
    FROM gsea_results
    WHERE
        comparison = :comparison
        AND
        '/' || UPPER(core_enrichment) || '/'
        LIKE
        '%/' || UPPER(:gene_symbol) || '/%'
    ORDER BY
        padj;
    """

    return fetch_dataframe(
        query,
        {
            "gene_symbol": gene_symbol,
            "comparison": comparison
        }
    )
# ==========================================================
# COMPARISON QUERIES
# ==========================================================

# ----------------------------------------------------------
# DATASETS BY COUNTRY
# ----------------------------------------------------------

def get_datasets_by_country(country):

    query = """
    SELECT
        dataset_id,
        name,
        country,
        tissue,
        platform,
        sample_size
    FROM datasets
    WHERE LOWER(country)=LOWER(:country)
    ORDER BY dataset_id;
    """

    return fetch_dataframe(
        query,
        {"country": country}
    )


# ----------------------------------------------------------
# COUNTRY vs COUNTRY
# ----------------------------------------------------------

def compare_countries(country1, country2):

    query = """
    SELECT
        dataset_id,
        name,
        country,
        tissue,
        platform,
        sample_size
    FROM datasets
    WHERE LOWER(country) IN
    (
        LOWER(:country1),
        LOWER(:country2)
    )
    ORDER BY
        country,
        dataset_id;
    """

    return fetch_dataframe(
        query,
        {
            "country1": country1,
            "country2": country2
        }
    )


# ----------------------------------------------------------
# COUNTRY SUMMARY
# ----------------------------------------------------------

def country_summary(country):

    query = """
    SELECT
        country,
        COUNT(dataset_id) AS total_datasets,
        SUM(sample_size) AS total_samples
    FROM datasets
    WHERE LOWER(country)=LOWER(:country)
    GROUP BY country;
    """

    return fetch_dataframe(
        query,
        {"country": country}
    )


# ----------------------------------------------------------
# ALL COUNTRIES
# ----------------------------------------------------------

def get_all_countries():

    query = """
    SELECT DISTINCT
        country
    FROM datasets
    ORDER BY country;
    """

    return fetch_dataframe(query)


# ----------------------------------------------------------
# DATASETS BY TISSUE
# ----------------------------------------------------------

def get_datasets_by_tissue(tissue):

    query = """
    SELECT
        dataset_id,
        name,
        country,
        tissue,
        sample_size
    FROM datasets
    WHERE LOWER(tissue)=LOWER(:tissue)
    ORDER BY dataset_id;
    """

    return fetch_dataframe(
        query,
        {"tissue": tissue}
    )


# ----------------------------------------------------------
# TISSUE COMPARISON
# ----------------------------------------------------------

def compare_tissues(tissue1, tissue2):

    query = """
    SELECT
        dataset_id,
        name,
        country,
        tissue,
        sample_size
    FROM datasets
    WHERE LOWER(tissue) IN
    (
        LOWER(:tissue1),
        LOWER(:tissue2)
    )
    ORDER BY
        tissue,
        dataset_id;
    """

    return fetch_dataframe(
        query,
        {
            "tissue1": tissue1,
            "tissue2": tissue2
        }
    )


# ----------------------------------------------------------
# PLATFORM COMPARISON
# ----------------------------------------------------------

def compare_platforms():

    query = """
    SELECT
        platform,
        COUNT(dataset_id) AS datasets,
        SUM(sample_size) AS samples
    FROM datasets
    GROUP BY platform
    ORDER BY datasets DESC;
    """

    return fetch_dataframe(query)


# ----------------------------------------------------------
# SAMPLE COUNTS BY COUNTRY
# ----------------------------------------------------------

def compare_country_samples(country1, country2):

    query = """
    SELECT
        d.country,
        COUNT(s.sample_id) AS total_samples
    FROM datasets d
    JOIN samples s
        ON d.dataset_id=s.dataset_id
    WHERE LOWER(d.country) IN
    (
        LOWER(:country1),
        LOWER(:country2)
    )
    GROUP BY d.country
    ORDER BY d.country;
    """

    return fetch_dataframe(
        query,
        {
            "country1": country1,
            "country2": country2
        }
    )


# ----------------------------------------------------------
# SAMPLE COUNTS BY CONDITION
# ----------------------------------------------------------

def sample_distribution(dataset_id):

    query = """
    SELECT
        severity,
        COUNT(sample_id) AS samples
    FROM samples
    WHERE dataset_id=:dataset_id
    GROUP BY severity
    ORDER BY severity;
    """

    return fetch_dataframe(
        query,
        {"dataset_id": dataset_id}
    )


# ----------------------------------------------------------
# COMPARE CONDITIONS
# ----------------------------------------------------------

def compare_conditions(dataset_id):

    query = """
    SELECT
        severity,
        COUNT(sample_id) AS sample_count
    FROM samples
    WHERE dataset_id=:dataset_id
    GROUP BY severity
    ORDER BY severity;
    """

    return fetch_dataframe(
        query,
        {"dataset_id": dataset_id}
    )


# ----------------------------------------------------------
# DATASET SUMMARY
# ----------------------------------------------------------

def dataset_summary(dataset_id):

    query = """
    SELECT
        dataset_id,
        name,
        country,
        tissue,
        platform,
        sample_size
    FROM datasets
    WHERE dataset_id=:dataset_id;
    """

    return fetch_dataframe(
        query,
        {"dataset_id": dataset_id}
    )


# ----------------------------------------------------------
# MULTIPLE DATASET SUMMARY
# ----------------------------------------------------------

def compare_datasets(dataset1, dataset2):

    query = """
    SELECT
        dataset_id,
        name,
        country,
        tissue,
        platform,
        sample_size
    FROM datasets
    WHERE dataset_id IN
    (
        :dataset1,
        :dataset2
    )
    ORDER BY dataset_id;
    """

    return fetch_dataframe(
        query,
        {
            "dataset1": dataset1,
            "dataset2": dataset2
        }
    )
