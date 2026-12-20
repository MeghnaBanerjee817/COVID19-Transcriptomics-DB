import os
import sys
import json
import pandas as pd
from typing import Any
import math

# ============================================================
# PROJECT PATH
# ============================================================

# Add the main project directory to Python's import path.
# This allows us to import the database package located at:
# C:\COVID19_Transcriptomics_DB\database

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


# ============================================================
# CHATBOT MODULES
# ============================================================

from chatbot.sql_generator import generate_query_plan
from chatbot.llm import answer_database_question


# Import the queries.py located inside:
# C:\COVID19_Transcriptomics_DB\database\queries.py

from database import queries
# ============================================================
# HELPER FUNCTIONS
# ============================================================

def convert_value(value: Any):
    """
    Convert NumPy/Pandas scalar values into normal Python values.

    This is important because PostgreSQL/psycopg2 can fail when
    given values such as numpy.int64.
    """

    if value is None:
        return None

    # NumPy/Pandas integer/float types
    if hasattr(value, "item"):
        try:
            return value.item()
        except Exception:
            pass

    # NaN / infinity
    if isinstance(value, float):
        if math.isnan(value) or math.isinf(value):
            return None

    return value


def clean_dataframe(df):
    """
    Clean a pandas DataFrame before sending it to the LLM.
    """

    if df is None:
        return df

    if not isinstance(df, pd.DataFrame):
        return df

    df = df.copy()

    for column in df.columns:
        df[column] = df[column].apply(convert_value)

    return df


def dataframe_to_text(df, max_rows=50):
    """
    Convert database results into structured JSON for accurate interpretation
    by the LLM.
    """

    if df is None:
        return "No database result was returned."

    if isinstance(df, str):
        return df

    if not isinstance(df, pd.DataFrame):
        return str(df)

    if df.empty:
        return "No matching records were found in the database."

    df = clean_dataframe(df)

    display_df = df.head(max_rows)

    records = (
        display_df.astype(object)
        .where(pd.notna(display_df), None)
        .to_dict(orient="records")
    )

    structured_result = {
        "total_records": len(df),
        "shown_records": len(display_df),
        "records": records
    }

    return json.dumps(
        structured_result,
        default=str,
        indent=2
    )

def get_first_value(df, column):
    """
    Safely retrieve the first value from a DataFrame column.
    """

    if df is None:
        return None

    if not isinstance(df, pd.DataFrame):
        return None

    if df.empty:
        return None

    if column not in df.columns:
        return None

    return convert_value(df.iloc[0][column])


def get_gene_id(gene_symbol):
    """
    Convert gene symbol to the database gene_id.

    Example:
        TP53 → 53871
    """

    if not gene_symbol:
        return None

    result = queries.get_gene_by_symbol(gene_symbol)

    if result is None or result.empty:
        return None

    gene_id = get_first_value(result, "gene_id")

    if gene_id is not None:
        try:
            return int(gene_id)
        except (TypeError, ValueError):
            pass

    return gene_id


# ============================================================
# QUERY EXECUTION
# ============================================================

def execute_query_plan(plan):
    """
    Execute a structured query plan using the functions
    available in queries.py.
    """

    if not isinstance(plan, dict):
        return "Invalid query plan."

    operation = plan.get("operation")

    # --------------------------------------------------------
    # PATHWAY TYPE CLARIFICATION
    # --------------------------------------------------------

    if operation == "clarification_required":

        return (
            "Which type of pathway analysis are you looking for: "
            "GO, KEGG, or GSEA?"
        )

    gene_symbol = plan.get("gene_symbol")
    dataset_id = plan.get("dataset_id")
    country = plan.get("country")
    condition = plan.get("condition")
    comparison = plan.get("comparison")
    module_name = plan.get("module_name")
    pathway_name = plan.get("pathway_name")
    ontology = plan.get("ontology")

    # --------------------------------------------------------
    # Convert dataset ID safely
    # --------------------------------------------------------

    if dataset_id is not None:
        try:
            dataset_id = int(dataset_id)
        except (TypeError, ValueError):
            pass

    # ========================================================
    # DATABASE STATISTICS
    # ========================================================

    if operation == "database_statistics":

        return queries.get_database_statistics()

    # ========================================================
    # GENE SEARCH
    # ========================================================

    if operation == "gene_search":

        if not gene_symbol:
            return "Please provide a gene symbol."

        result = queries.get_gene_by_symbol(gene_symbol)

        if result is None or result.empty:
            return f"No gene named {gene_symbol} was found in the database."

        return result

    # ========================================================
    # DIFFERENTIAL EXPRESSION
    # ========================================================

    if operation in ["differential_expression", "gene_expression"]:

        # Case 1:
        # Question specifically mentions a gene.
        #
        # Example:
        # "What differential expression results are available
        #  for TP53?"

        if gene_symbol:

            gene_id = get_gene_id(gene_symbol)

            if gene_id is None:
                return f"Gene {gene_symbol} was not found in the database."

            # IMPORTANT:
            # gene_id is explicitly converted to Python int above.
            #
            # This prevents:
            # psycopg2.ProgrammingError:
            # can't adapt type 'numpy.int64'

            if dataset_id is not None:
                return queries.get_gene_deg_by_dataset(
                    int(gene_id),
                    int(dataset_id)
                )

            if comparison:
                return queries.get_gene_deg_by_comparison(
                    int(gene_id),
                    comparison
                )

            return queries.get_gene_deg(int(gene_id))

        # ----------------------------------------------------
        # No gene specified.
        #
        # Current queries.py does not contain a general
        # "all upregulated genes" function.
        #
        # Therefore we give a clear message rather than
        # inventing a SQL query outside queries.py.
        # ----------------------------------------------------

        return (
            "The current query layer does not provide a general "
            "differential-expression gene-list function without "
            "specifying a gene. Please specify a gene, dataset, "
            "or use the DE results page."
        )
    # ========================================================
    # GENE Pathways
    # ========================================================
 
   
    if operation == "gene_pathways":

        if not gene_symbol:
            return "Please provide a gene symbol."

        # If the user specifically asks for KEGG pathways,
        # retrieve KEGG pathways only.
        if "kegg" in str(plan.get("question") or "").lower():

            gene_id = get_gene_id(gene_symbol)

            if gene_id is None:
                return f"Gene {gene_symbol} was not found in the database."

            return queries.get_gene_kegg(int(gene_id))

        # Otherwise retrieve all pathway associations
        # for the gene.
        return queries.get_gene_pathways_by_symbol(gene_symbol)
    # ========================================================
    # GENE GO
    # ========================================================
  
    if operation == "gene_go":
        if not gene_symbol:
            return "Please provide a gene symbol."

        result = queries.get_gene_go(gene_symbol)

        if result is None or result.empty:
            return "No GO terms were found for this gene."

        # Group repeated GO terms
        grouped = (
            result.groupby("go_term_name", as_index=False)
            .agg(
                ontology=("ontology", lambda x: ", ".join(
                    sorted(set(str(v) for v in x if pd.notna(v)))
                )),
                datasets=("dataset_id", lambda x: ", ".join(
                    sorted(set(str(v) for v in x if pd.notna(v)))
                )),
                comparisons=("comparison", lambda x: "; ".join(
                    sorted(set(str(v) for v in x if pd.notna(v)))
                )),
                min_padj=("padj", "min"),
                min_qvalue=("qvalue", "min")
            )
            .sort_values("min_padj")
        )

        return grouped
    

    # ========================================================
    # GENE GSEA
    # ========================================================

    if operation == "gene_gsea":

        if not gene_symbol:
            return "Please provide a gene symbol."

        # If dataset was specified, use the more specific function.
        if dataset_id is not None:
            return queries.get_gene_gsea_dataset(
                gene_symbol,
                int(dataset_id)
            )

        # If comparison was specified, use the comparison function.
        if comparison:
            return queries.get_gene_gsea_comparison(
                gene_symbol,
                comparison
            )

        # Otherwise retrieve GSEA pathways containing the gene.
        return queries.get_gene_gsea(gene_symbol)

    # ========================================================
    # GO ENRICHMENT
    # ========================================================

    if operation == "go_enrichment":

        if dataset_id is not None and comparison:
            return queries.get_go_by_comparison(
                int(dataset_id),
                comparison
            )

        if dataset_id is not None and ontology:
            return queries.get_go_by_ontology(
                int(dataset_id),
                ontology
            )

        if dataset_id is not None:
            return queries.get_go_results(
                int(dataset_id)
            )

        # If the question is actually about a gene,
        # use gene-specific GO retrieval.
        if gene_symbol:
            return queries.get_gene_go(gene_symbol)

        return (
            "A dataset ID is required for general GO enrichment "
            "results. For gene-specific GO terms, provide a gene "
            "symbol."
        )

    # ========================================================
    # KEGG ENRICHMENT
    # ========================================================

    if operation == "kegg_enrichment":

        if dataset_id is not None and comparison:
            return queries.get_kegg_by_comparison(
                int(dataset_id),
                comparison
            )

        if dataset_id is not None:
            return queries.get_kegg_results(
                int(dataset_id)
            )

        # If gene was specified, retrieve its KEGG pathways.
        if gene_symbol:

            gene_id = get_gene_id(gene_symbol)

            if gene_id is None:
                return f"Gene {gene_symbol} was not found."

            return queries.get_gene_kegg(int(gene_id))

        return (
            "A dataset ID is required for general KEGG enrichment "
            "results. For gene-specific KEGG pathways, provide a "
            "gene symbol."
        )

    # ========================================================
    # GSEA
    # ========================================================

    if operation == "gsea":

        if gene_symbol:

            if dataset_id is not None:
                return queries.get_gene_gsea_dataset(
                    gene_symbol,
                    int(dataset_id)
                )

            if comparison:
                return queries.get_gene_gsea_comparison(
                    gene_symbol,
                    comparison
                )

            return queries.get_gene_gsea(gene_symbol)

        if dataset_id is not None and comparison:
            return queries.get_gsea_by_comparison(
                int(dataset_id),
                comparison
            )

        if dataset_id is not None:
            return queries.get_gsea_results(
                int(dataset_id)
            )

        if pathway_name:
            return queries.search_gsea(pathway_name)

        return (
            "Please specify a dataset, comparison, gene, "
            "or pathway for the GSEA query."
        )

    # ========================================================
    # WGCNA MODULE / GENE MODULES
    # ========================================================

    if operation == "wgcna_module":

        # Your current queries.py provides functions for
        # retrieving modules associated with a gene.
        #
        # It does NOT currently provide:
        #
        #   get_genes_in_module(module_name)
        #
        # Therefore do not invent a function here.

        if gene_symbol:

            gene_id = get_gene_id(gene_symbol)

            if gene_id is None:
                return f"Gene {gene_symbol} was not found."

            if dataset_id is not None:
                return queries.get_gene_module_by_dataset(
                    int(gene_id),
                    int(dataset_id)
                )

            return queries.get_gene_modules(
                int(gene_id)
            )

        return (
            "The current queries.py supports retrieving WGCNA "
            "modules associated with a gene, but it does not yet "
            "provide a function for listing all genes belonging "
            "to a module such as blue."
        )

    # ========================================================
    # HUB GENES
    # ========================================================

    if operation == "hub_genes":

        if gene_symbol:

            gene_id = get_gene_id(gene_symbol)

            if gene_id is None:
                return f"Gene {gene_symbol} was not found."

            result = queries.get_gene_modules(
                int(gene_id)
            )

            if result is None or result.empty:
                return "No WGCNA module information was found."

            if "is_hub" in result.columns:
                return result[result["is_hub"] == True]

            return result

        return (
            "The current query layer supports retrieving hub "
            "status for a specified gene, but does not yet "
            "provide a general hub-gene list."
        )

    # ========================================================
    # DATASET SEARCH
    # ========================================================

    if operation == "dataset_search":

        if country:
            return queries.get_datasets_by_country(country)

        if pathway_name:
            return queries.search_dataset(pathway_name)

        if condition:
            return queries.search_dataset(condition)

        return queries.get_all_datasets()

    # ========================================================
    # DATASET COMPARISON
    # ========================================================

    if operation == "dataset_comparison":

        # If two dataset IDs are supplied in the plan.
        dataset1 = plan.get("dataset1")
        dataset2 = plan.get("dataset2")

        if dataset1 is not None and dataset2 is not None:

            return queries.compare_datasets(
                int(dataset1),
                int(dataset2)
            )

        country1 = plan.get("country1")
        country2 = plan.get("country2")

        if country1 and country2:

            return queries.compare_countries(
                country1,
                country2
            )

        return (
            "Please provide two datasets or two countries "
            "for comparison."
        )

    # ========================================================
    # SAMPLE SEARCH
    # ========================================================

    if operation == "sample_search":

        if dataset_id is not None and condition:
            return queries.get_samples_by_condition(
                int(dataset_id),
                condition
            )

        if dataset_id is not None:
            return queries.get_samples(
                int(dataset_id)
            )

        return queries.get_all_samples()

    # ========================================================
    # PLOT SEARCH
    # ========================================================

    if operation == "plot_search":

        # There is currently no plot-search function visible
        # in the uploaded queries.py.
        return (
            "The plot metadata table exists in the database, "
            "but the current queries.py does not yet expose a "
            "plot-search function."
        )

    # ========================================================
    # GENERAL QUESTION
    # ========================================================

    if operation == "general_question":

        return (
            "This question does not require a database lookup. "
            "It will be answered using the language model."
        )

    # ========================================================
    # UNKNOWN OPERATION
    # ========================================================

    return f"Unsupported chatbot operation: {operation}"


# ============================================================
# LLM ANSWER GENERATION
# ============================================================

def generate_final_answer(question, plan, database_result):
    """
    Ask the LLM to explain the database result.

    The LLM is instructed to use the database result as the
    source of truth and not invent database facts.
    """
    
    # ========================================================
    # MISSING DATABASE RESULT HANDLING
    # ========================================================

    if database_result is None:
        return (
            "No database result was returned for this query. "
            "Please try rephrasing your question."
        )

    if isinstance(database_result, pd.DataFrame):
        if database_result.empty:

            gene_symbol = plan.get("gene_symbol")
            operation = plan.get("operation", "unknown")

            gene_text = (
                f" for {gene_symbol}" if gene_symbol else ""
            )

            return (
                f"No matching records were retrieved{gene_text} "
                f"for the requested operation ({operation}).\n\n"
                "The query may require different search criteria "
                "or a more specific question."
            )

    if isinstance(database_result, str):
        if plan.get("operation") != "general_question":
            return database_result
    
    # ========================================================
    # DETERMINISTIC DIFFERENTIAL EXPRESSION SUMMARY
    # ========================================================

    if (
        plan.get("operation") in [
            "differential_expression",
            "gene_expression"
        ]
        and isinstance(database_result, pd.DataFrame)
        and "log2fc" in database_result.columns
    ):

        gene_symbol = (
            plan.get("gene_symbol") or "the requested gene"
        )

        df = database_result.copy()

        log2fc = pd.to_numeric(
            df["log2fc"], errors="coerce"
        )

        total_records = len(df)

        total_datasets = df["dataset_id"].nunique()

        upregulated = int((log2fc > 0).sum())

        downregulated = int((log2fc < 0).sum())

        unchanged = int((log2fc == 0).sum())

        missing = int(log2fc.isna().sum())

        lines = [
            f"**Differential expression results for {gene_symbol}**",
            "",
            f"A total of {total_records} differential expression "
            f"records were retrieved from {total_datasets} "
            "distinct datasets.",
            "",
            f"- Positive log2FC records: {upregulated}",
            f"- Negative log2FC records: {downregulated}",
            f"- Zero log2FC records: {unchanged}",
            f"- Missing log2FC values: {missing}"
        ]

        if "padj" in df.columns:

            padj = pd.to_numeric(
                df["padj"], errors="coerce"
            )

            significant = int((padj < 0.05).sum())

            lines.append(
                f"- Records with adjusted p-value < 0.05: "
                f"{significant}/{total_records}"
            )

        lines.extend([
            "",
            "**Expression pattern:**",
            ""
        ])

        if downregulated == total_records:

            lines.append(
                f"{gene_symbol} shows a consistently negative "
                "log2 fold change across all retrieved records."
            )

        elif upregulated == total_records:

            lines.append(
                f"{gene_symbol} shows a consistently positive "
                "log2 fold change across all retrieved records."
            )

        elif upregulated > 0 and downregulated > 0:

            lines.append(
                f"{gene_symbol} shows mixed expression patterns "
                "across the retrieved comparisons."
            )

        else:

            lines.append(
                "The retrieved records do not establish "
                "a uniform direction of expression change."
            )

        lines.extend([
            "",
            "**Dataset-specific results:**",
            ""
        ])

        for _, row in df.iterrows():

            dataset_id = row.get("dataset_id")
            comparison = row.get("comparison")
            fc = row.get("log2fc")
            adjusted_p = row.get("padj")

            fc_text = (
                "Not available"
                if pd.isna(fc)
                else f"{float(fc):.4f}"
            )

            padj_text = (
                "Not available"
                if pd.isna(adjusted_p)
                else f"{adjusted_p:.3e}"
            )

            lines.append(
                f"- **Dataset {dataset_id}:** "
                f"{comparison}; "
                f"log2FC: {fc_text}; "
                f"Adjusted p-value: {padj_text}."
            )

        lines.extend([
            "",
            "**Interpretation note:** Different datasets may "
            "contain different disease severity comparisons. "
            "Consistency across retrieved records does not "
            "necessarily establish replication across identical "
            "experimental comparisons. Missing records do not "
            "necessarily indicate absence of differential expression.",
            "",
            "The complete differential expression records "
            "are displayed in the database results table below."
        ])

        return "\n".join(lines)

    # ========================================================
    # DETERMINISTIC WGCNA SUMMARY
    # ========================================================

    if (
        plan.get("operation") == "wgcna_module"
        and isinstance(database_result, pd.DataFrame)
    ):

        gene_symbol = plan.get("gene_symbol") or "the requested gene"

        lines = [
            f"**WGCNA module information for {gene_symbol}**",
            "",
            f"A total of {len(database_result)} WGCNA records "
            "were retrieved from the database.",
            ""
        ]

        for _, row in database_result.iterrows():

            dataset_id = row.get("dataset_id")
            module_id = row.get("module_id")
            module_name = row.get("module_name")
            is_hub = row.get("is_hub")
            kme = row.get("kme")
            kme_pvalue = row.get("kme_pvalue")

            hub_text = (
                "Not available" if pd.isna(is_hub)
                else "Yes" if bool(is_hub)
                else "No"
            )

            kme_text = (
                "Not available" if pd.isna(kme)
                else f"{float(kme):.4f}"
            )

            pvalue_text = (
                "Not available" if pd.isna(kme_pvalue)
                else f"{kme_pvalue:.3e}"
            )

            lines.append(
                f"- **Dataset {dataset_id}:** "
                f"Module {module_name} (ID: {module_id}); "
                f"Hub gene: {hub_text}; "
                f"kME: {kme_text}; "
                f"kME p-value: {pvalue_text}."
            )

        lines.append("")
        lines.append(
            "The complete WGCNA records are displayed "
            "in the database results table below."
        )

        return "\n".join(lines)


    # ========================================================
    # SIMPLE GENE OVERVIEW
    # ========================================================

    if (
        plan.get("operation") == "gene_search"
        and isinstance(database_result, pd.DataFrame)
        and not database_result.empty
    ):

        row = database_result.iloc[0]

        gene_symbol = row.get("gene_symbol", "")
        gene_name = row.get("gene_name", "")
        ensembl_id = row.get("ensembl_id", "")
        gene_id = row.get("gene_id", "")

        return (
            f"**{gene_symbol} — {gene_name}**\n\n"
            f"{gene_symbol} is the gene symbol for {gene_name}.\n\n"
            f"**Ensembl ID:** {ensembl_id}  \n"
            f"**Database Gene ID:** {gene_id}\n\n"
            "The database record for this gene is shown below."
        )
    
    max_rows = 15 if plan.get("operation") == "gene_go" else 50
    result_text = dataframe_to_text(
        database_result,
        max_rows=max_rows
    )

    plan_text = json.dumps(
        plan,
        indent=2,
        default=str
    )

    prompt = f"""
You are the AI assistant for a COVID-19 Transcriptomics Database.

Answer the user's question using the database result provided below.

IMPORTANT RULES:

1. Use the database result as the source of truth.
2. Do NOT invent genes, pathways, GO terms, statistics,
   datasets, comparisons, or numerical values.
3. If the database result says no records were found,
   clearly say that no matching records were found.
4. Preserve the exact biological meaning of the result.
5. If there are multiple records, summarize them clearly.
6. For differential expression:
   - explain up/down regulation correctly
   - report log2FC when useful
   - report adjusted p-value when useful
   - mention the dataset and comparison
7. For GO/KEGG/GSEA:
   - mention pathway/term names
   - mention dataset/comparison when available
   - mention adjusted p-values when available
8. Do not claim that something is biologically significant
   unless the database result supports it.
9. Keep the answer concise but scientifically informative.
10. If the database result is an error or says that a particular
    operation is unsupported, report that honestly.

USER QUESTION:
{question}

QUERY PLAN:
{plan_text}

DATABASE RESULT:
{result_text}

Now provide the final answer to the user.
"""

    try:
        answer = answer_database_question(
            question,
            result_text
        )

        if answer is None:
            return "The language model did not return an answer."

        return str(answer).strip()

    except Exception as e:

        # If LLM fails, still return the database information
        # rather than losing the actual result.
        return (
            "The database query was successful, but the language "
            f"model could not generate the explanation.\n\n"
            f"Database result:\n{result_text}\n\n"
            f"LLM error: {e}"
        )


# ============================================================
# MAIN CHATBOT FUNCTION
# ============================================================


# ============================================================
# FAST RULE-BASED QUERY PROCESSING
# ============================================================

def fast_query_plan(question):

    q = " ".join(question.lower().strip().split())
    q = q.rstrip("?.!")

    statistics_questions = {
        "show me the database statistics",
        "show the database statistics",
        "database statistics",
        "show database statistics",
        "give me the database statistics"
    }

    if q in statistics_questions:
        return {
            "operation": "database_statistics",
            "processing_mode": "rule_based"
        }

    count_questions = {
        "how many samples are present in the database": "samples",
        "how many samples are in the database": "samples",
        "how many samples are available": "samples",
        "how many samples are present": "samples",
        "how many samples": "samples",
        "how many genes are present in the database": "genes",
        "how many genes are available": "genes",
        "how many genes": "genes",
        "how many datasets are available": "datasets",
        "how many datasets are present in the database": "datasets",
        "how many datasets": "datasets"
    }

    if q in count_questions:
        return {
            "operation": "database_statistics",
            "requested_count": count_questions[q],
            "processing_mode": "rule_based"
        }

    dataset_questions = {
        "list all available datasets",
        "list all datasets",
        "show me all datasets",
        "show all datasets",
        "what datasets are available"
    }

    if q in dataset_questions:
        return {
            "operation": "dataset_search",
            "processing_mode": "rule_based"
        }

    # Unrecognised questions continue to the LLM.
    return None


# ============================================================
# FAST RESPONSE GENERATION WITHOUT LLM
# ============================================================

def fast_query_answer(plan, database_result):

    if not isinstance(database_result, pd.DataFrame):
        return "The database query could not be completed."

    if database_result.empty:
        return "No matching records were found."

    operation = plan.get("operation")

    if operation == "database_statistics":

        row = database_result.iloc[0]
        requested_count = plan.get("requested_count")

        if requested_count:
            value = row.get(requested_count)

            if pd.isna(value):
                return "The requested count is unavailable."

            return (
                f"There are **{int(value):,} "
                f"{requested_count}** in the database."
            )

        labels = {
            "datasets": "Datasets",
            "genes": "Gene records",
            "samples": "Samples",
            "de_results": "Differential expression results",
            "modules": "WGCNA modules",
            "gene_modules": "Gene-module associations",
            "go_results": "GO enrichment results",
            "kegg_results": "KEGG enrichment results",
            "gsea_results": "GSEA results",
            "plots": "Plots"
        }

        lines = ["The database contains the following statistics:\n"]

        for column, label in labels.items():

            if column in row.index and pd.notna(row[column]):
                lines.append(
                    f"- **{label}:** {int(row[column]):,}"
                )

        return "\n".join(lines)

    if operation == "dataset_search":

        return (
            f"The database contains **{len(database_result)} "
            "dataset records**.\n\n"
            "The available datasets are displayed in the table below."
        )

    return "This query is not supported by the fast processing route."

def chatbot(question, show_debug=False):
    """
    Complete chatbot pipeline.

    Parameters
    ----------
    question : str
        User's natural-language question.

    show_debug : bool
        If True, returns the query plan and database result
        along with the final answer.

    Returns
    -------
    str or dict
        Final answer, or debug information.
    """

    if not question or not str(question).strip():

        return "Please enter a question."

    question = str(question).strip()

    # --------------------------------------------------------
    # STEP 1 — Generate structured query plan
    # --------------------------------------------------------

    try:

        plan = fast_query_plan(question)
        if plan is None:
            plan = generate_query_plan(question)

    except Exception as e:

        return (
            "I could not understand the database query.\n\n"
            f"Error: {e}"
        )

    # --------------------------------------------------------
    # STEP 2 — Validate plan
    # --------------------------------------------------------

    if not isinstance(plan, dict):

        return (
            "The query planner did not return a valid query plan."
        )

    # --------------------------------------------------------
    # STEP 3 — Execute database query
    # --------------------------------------------------------

    try:

        database_result = execute_query_plan(plan)

    except Exception as e:

        database_result = (
            "Database query failed.\n\n"
            f"Error: {e}"
        )

    # --------------------------------------------------------
    # STEP 4 — Generate final LLM answer
    # --------------------------------------------------------

    if plan.get("processing_mode") == "rule_based":
        final_answer = fast_query_answer(
            plan,
            database_result
        )

        requested_count = plan.get("requested_count")

        if (
            requested_count
            and isinstance(database_result, pd.DataFrame)
            and requested_count in database_result.columns
        ):
            database_result = database_result[
                [requested_count]
            ].copy()

    else:

        final_answer = generate_final_answer(
            question,
            plan,
            database_result
        )

    # --------------------------------------------------------
    # DEBUG MODE
    # --------------------------------------------------------

    if show_debug:

        return {
            "question": question,
            "plan": plan,
            "database_result": database_result,
            "answer": final_answer
        }

    return final_answer


# ============================================================
# TEST DISPLAY
# ============================================================

def print_test_result(question):

    print("=" * 70)
    print("COVID-19 Transcriptomics AI Chatbot")
    print("Chatbot Engine Test")
    print("=" * 70)

    print("\nUser question:")
    print(question)

    print("\n" + "-" * 70)
    print("QUERY PLAN")
    print("-" * 70)

    try:

        plan = generate_query_plan(question)

        print(
            json.dumps(
                plan,
                indent=2,
                default=str
            )
        )

    except Exception as e:

        print("ERROR generating query plan:")
        print(e)
        return

    print("\n" + "-" * 70)
    print("DATABASE RESULT")
    print("-" * 70)

    try:

        database_result = execute_query_plan(plan)

        if isinstance(database_result, pd.DataFrame):

            if database_result.empty:
                print("No matching records found.")

            else:
                print(
                    clean_dataframe(database_result)
                    .head(20)
                    .to_string(index=False)
                )

        else:

            print(database_result)

    except Exception as e:

        print("ERROR:")
        print(e)
        return

    print("\n" + "-" * 70)
    print("FINAL LLM ANSWER")
    print("-" * 70)

    try:

        final_answer = generate_final_answer(
            question,
            plan,
            database_result
        )

        print(final_answer)

    except Exception as e:

        print("ERROR generating final answer:")
        print(e)

    print("\n" + "=" * 70)
    print("CHATBOT TEST COMPLETED")
    print("=" * 70)
    print()


# ============================================================
# DIRECT TEST
# ============================================================

if __name__ == "__main__":

    test_questions = [

        "What is TP53?",

        "What differential expression results are available for TP53?",

        "What pathways are associated with TP53?",

        "What GO terms are associated with TP53?",

        "What GSEA pathways contain TP53?",

        "Show the database statistics."

    ]

    for question in test_questions:

        print_test_result(question)
