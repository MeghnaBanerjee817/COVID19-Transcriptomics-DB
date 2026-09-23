"""
============================================================
sql_generator.py
COVID-19 Transcriptomics Database Chatbot

Purpose:
    Convert a user's natural-language question into a
    structured request that can be handled using the
    existing functions in queries.py.

IMPORTANT:
    The LLM does NOT directly modify the database.
    Only read operations are allowed.
============================================================
"""

import json
import re

from chatbot.config import MODEL_NAME, TEMPERATURE
from chatbot.llm import generate_response


# ============================================================
# DATABASE SCHEMA DESCRIPTION
# ============================================================

DATABASE_SCHEMA = """
COVID-19 Transcriptomics Database

TABLE: genes
Columns:
    gene_id
    ensembl_id
    gene_symbol
    gene_name

TABLE: datasets
Columns:
    dataset_id
    name
    continent
    country
    tissue
    geo_accession
    sequencing_platform
    sequencing_strategy
    library_layout
    organism

TABLE: samples
Columns:
    sample_id
    sample_name
    dataset_id
    severity
    age
    gender
    batch

TABLE: de_results
Columns:
    de_id
    dataset_id
    comparison
    gene_id
    log2fc
    pvalue
    padj
    base_mean
    direction
    lfc_se
    stat

TABLE: modules
Columns:
    module_id
    module_name
    dataset_id

TABLE: gene_modules
Columns:
    gene_id
    module_id
    kme
    dataset_id
    is_hub
    kme_pvalue

TABLE: go_results
Columns:
    id
    dataset_id
    comparison
    go_term_id
    gene_ratio
    bg_ratio
    pvalue
    padj
    qvalue
    gene_count
    gene_list
    pathway_name
    analysis_type
    module_name
    gene_ratio_numeric
    bg_ratio_numeric

TABLE: go_terms
Columns:
    go_term_id
    go_term_name
    ontology

TABLE: kegg_results
Columns:
    kegg_id
    dataset_id
    comparison
    pathway_id
    pathway_name
    gene_ratio
    bg_ratio
    pvalue
    padj
    qvalue
    gene_count
    gene_list
    gene_ratio_numeric
    bg_ratio_numeric
    analysis_type
    module_name

TABLE: gsea_results
Columns:
    gsea_id
    dataset_id
    comparison
    pathway_id
    pathway_name
    set_size
    enrichment_score
    nes
    pvalue
    padj
    qvalue
    core_enrichment

TABLE: pathways
Columns:
    pathway_id
    pathway_name
    source
    external_id

TABLE: gene_pathways
Columns:
    gene_id
    pathway_id

TABLE: enrichment_results
Columns:
    enrichment_id
    pathway_id
    dataset_id
    comparison
    pvalue
    padj

TABLE: plots
Columns:
    plot_id
    dataset_id
    comparison
    plot_type
    analysis_type
    file_path
    description
    module
"""


# ============================================================
# ALLOWED OPERATIONS
# ============================================================

ALLOWED_OPERATIONS = [
    "gene_search",
    "gene_expression",

    # Gene-specific biological information
    "gene_pathways",
    "gene_go",
    "gene_gsea",

    

    # Enrichment / analysis results
    "differential_expression",
    "go_enrichment",
    "kegg_enrichment",
    "gsea",

    # WGCNA
    "wgcna_module",
    "hub_genes",

    # Dataset / sample information
    "dataset_search",
    "dataset_comparison",
    "sample_search",

    # Plots / database
    "plot_search",
    "database_statistics",

    # General questions / clarification
    "general_question",
    "clarification_required",
    ]


# ============================================================
# SYSTEM PROMPT
# ============================================================

SYSTEM_PROMPT = f"""
You are the query-planning component of a COVID-19
Transcriptomics Database chatbot.

Your job is to understand a user's natural-language question
and identify what database operation is required.

You MUST use only the database schema provided below.

{DATABASE_SCHEMA}

Allowed operations:

{", ".join(ALLOWED_OPERATIONS)}

Return ONLY valid JSON.

The JSON must have exactly these fields:

{{
    "operation": "...",
    "gene_symbol": null,
    "dataset_id": null,
    "country": null,
    "condition": null,
    "comparison": null,
    "module_name": null,
    "pathway_name": null,
    "ontology": null,
    "limit": 10,
    "question": "..."
}}

Rules:

1. Do not invent database values.

2. If the user mentions a gene such as TP53, IL6, ACE2,
   IFITM3 etc., put it in gene_symbol.

3. If the user mentions a dataset ID, put the numeric
   value in dataset_id.

4. If the user mentions a country, put it in country.

5. If the user mentions a COVID-19 severity/condition,
   put it in condition.

6. If the user gives a comparison such as:
       Mild_vs_Healthy
       Severe_vs_Moderate
       Asymptomatic_vs_Healthy

   put it in comparison.

7. For WGCNA/module questions, put the module name
   in module_name if explicitly mentioned.

8. For pathway questions, put the pathway name in
   pathway_name if explicitly mentioned.

9. For GO questions, identify the ontology if explicitly
   mentioned, such as BP, MF or CC.

10. If the user uses "vs", "versus", "compared with",
    "compared to", or explicitly provides a comparison such as
    Mild_vs_Healthy, Severe_vs_Moderate, or
    Asymptomatic_vs_Healthy, ALWAYS put the comparison in
    the "comparison" field.

    Do NOT put a comparison string such as
    "Mild_vs_Healthy" in the "condition" field.

    The "condition" field should contain only a single
    condition/severity such as Healthy, Asymptomatic, Mild,
    Moderate, or Severe.

11. Do not generate SQL.

12. Do not execute SQL.

13. Do not invent table names or column names.

14. If the question cannot be answered from the database,
    use operation = "general_question".

15. Keep limit between 1 and 50.

16. Distinguish gene-specific questions from enrichment-analysis
    questions.

17. For a simple question asking what a gene is, what a gene represents,
    or basic information about a specific gene, use operation =
    "gene_search".

    Examples:
    - "What is TP53?"
    - "Tell me about TP53."
    - "What is the TP53 gene?"
    - "Give me information about IL6."

    Put the gene symbol in "gene_symbol".

    Do NOT use "database_statistics" for a gene question.


17. If the user asks about pathways associated with a specific gene,
    use operation = "gene_pathways".

    Examples:
    - "What pathways are associated with TP53?"
    - "Which pathways contain TP53?"
    - "What pathways is TP53 involved in?"
    - "Show pathways associated with TP53."

    Put the gene symbol in "gene_symbol".

18. If the user asks about GO terms associated with a specific gene,
    use operation = "gene_go".

    Examples:
    - "What GO terms are associated with TP53?"
    - "Which GO terms contain TP53?"
    - "What biological processes are associated with TP53?"
    - "Show GO terms for TP53."

    Put the gene symbol in "gene_symbol".

19. If the user asks about GSEA pathways associated with a specific
    gene, use operation = "gene_gsea".

    Examples:
    - "What GSEA pathways contain TP53?"
    - "Which GSEA pathways include TP53?"
    - "What GSEA pathways is TP53 involved in?"

    Put the gene symbol in "gene_symbol".

20. Use "go_enrichment" ONLY when the user explicitly asks about
    GO enrichment, GO terms, Gene Ontology, biological processes,
    molecular functions, or cellular components.

    Examples:
    - "Show GO enrichment for Severe COVID"
    - "Which GO terms are enriched in Mild vs Healthy?"
    - "Show BP enrichment for dataset 2"
    - "Which biological processes are enriched in Severe COVID?"

21. Use "kegg_enrichment" ONLY when the user explicitly mentions
    KEGG or asks specifically about KEGG pathways.

    Examples:
    - "Which KEGG pathways are enriched in Mild vs Healthy?"
    - "Show KEGG enrichment for Severe_vs_Healthy"
    - "What KEGG pathways are enriched in Severe COVID?"

22. Use "gsea" ONLY when the user explicitly mentions GSEA
    or Gene Set Enrichment Analysis.

    Examples:
    - "Show GSEA results for Mild_vs_Healthy"
    - "Which pathways are enriched by GSEA in dataset 2?"

23. If the user asks about "pathways" without explicitly specifying
    GO, KEGG, or GSEA, do NOT assume which analysis they mean.

    Use operation = "clarification_required".

    Do not execute a database query until the user specifies
    GO, KEGG, or GSEA.

    Examples:
    - "Which pathways are enriched in Mild vs Healthy?"
    - "Which pathways are significant in Severe COVID?"
    - "Show me the enriched pathways."

    For these questions, the chatbot should ask the user:

    "Which type of pathway analysis are you looking for:
    GO, KEGG, or GSEA?"


24. If a question contains a specific gene AND asks for a particular
    type of biological information, choose the corresponding
    gene-specific operation:

    pathways → gene_pathways
    GO terms → gene_go
    GSEA pathways → gene_gsea
    differential expression → gene_expression

Examples:

User:
"What pathways are associated with TP53?"

Return:
{{
    "operation": "gene_pathways",
    "gene_symbol": "TP53",
    "dataset_id": null,
    "country": null,
    "condition": null,
    "comparison": null,
    "module_name": null,
    "pathway_name": null,
    "ontology": null,
    "limit": 10,
    "question": "What pathways are associated with TP53?"
}}

User:
"What GO terms are associated with TP53?"

Return:
{{
    "operation": "gene_go",
    "gene_symbol": "TP53",
    "dataset_id": null,
    "country": null,
    "condition": null,
    "comparison": null,
    "module_name": null,
    "pathway_name": null,
    "ontology": null,
    "limit": 10,
    "question": "What GO terms are associated with TP53?"
}}

User:
"What GSEA pathways contain TP53?"

Return:
{{
    "operation": "gene_gsea",
    "gene_symbol": "TP53",
    "dataset_id": null,
    "country": null,
    "condition": null,
    "comparison": null,
    "module_name": null,
    "pathway_name": null,
    "ontology": null,
    "limit": 10,
    "question": "What GSEA pathways contain TP53?"
}}

User:
"What is the differential expression of TP53?"

Return:
{{
    "operation": "gene_expression",
    "gene_symbol": "TP53",
    "dataset_id": null,
    "country": null,
    "condition": null,
    "comparison": null,
    "module_name": null,
    "pathway_name": null,
    "ontology": null,
    "limit": 10,
    "question": "What is the differential expression of TP53?"
}}
"""


# ============================================================
# CLEAN LLM RESPONSE
# ============================================================

def clean_json_response(response):
    """
    Extract JSON from the LLM response.

    Sometimes an LLM returns JSON inside markdown
    code fences. This function removes those fences.
    """

    if response is None:
        raise ValueError("LLM returned no response.")

    response = str(response).strip()

    # Remove markdown code fences
    response = re.sub(
        r"^```json\s*",
        "",
        response,
        flags=re.IGNORECASE
    )

    response = re.sub(
        r"^```\s*",
        "",
        response
    )

    response = re.sub(
        r"\s*```$",
        "",
        response
    )

    # Find the first JSON object if extra text exists
    start = response.find("{")
    end = response.rfind("}")

    if start == -1 or end == -1:
        raise ValueError(
            "The LLM did not return a valid JSON object."
        )

    return response[start:end + 1]


# ============================================================
# VALIDATE REQUEST
# ============================================================

def validate_request(request):
    """
    Validate the structured request returned by the LLM.
    """

    if not isinstance(request, dict):
        raise ValueError(
            "LLM response is not a dictionary."
        )

    required_fields = [
        "operation",
        "gene_symbol",
        "dataset_id",
        "country",
        "condition",
        "comparison",
        "module_name",
        "pathway_name",
        "ontology",
        "limit",
        "question",
    ]

    for field in required_fields:

        if field not in request:
            request[field] = None

    operation = request.get("operation")

    if operation not in ALLOWED_OPERATIONS:

        request["operation"] = "general_question"

    # --------------------------------------------------------
    # Validate limit
    # --------------------------------------------------------

    try:

        limit = int(request.get("limit", 10))

    except (TypeError, ValueError):

        limit = 10

    limit = max(1, min(limit, 50))

    request["limit"] = limit

    # --------------------------------------------------------
    # Clean strings
    # --------------------------------------------------------

    for field in [
        "gene_symbol",
        "country",
        "condition",
        "comparison",
        "module_name",
        "pathway_name",
        "ontology",
        "question",
    ]:

        value = request.get(field)

        if value is not None:

            value = str(value).strip()

            if value == "":
                value = None

            request[field] = value
    # --------------------------------------------------------
    # Fix comparison accidentally placed in condition
    # --------------------------------------------------------

    condition_value = request.get("condition")
    comparison_value = request.get("comparison")

    if condition_value:

        condition_text = str(condition_value).strip()

        if (
            "_vs_" in condition_text
            or " vs " in condition_text.lower()
            or " versus " in condition_text.lower()
            or " compared with " in condition_text.lower()
            or " compared to " in condition_text.lower()
        ):

            if not comparison_value:
                request["comparison"] = condition_text

            request["condition"] = None


    # --------------------------------------------------------
    # Deterministic pathway clarification
    # --------------------------------------------------------

    question_text = str(request.get("question") or "").lower()

    # --------------------------------------------------------
    # Gene-specific KEGG pathway routing
    # --------------------------------------------------------

    if (
        request.get("gene_symbol")
        and "kegg" in question_text
        and "pathway" in question_text
    ):
        request["operation"] = "gene_pathways"

    has_gene = bool(request.get("gene_symbol"))

    mentions_go = (
        "go enrichment" in question_text
        or "go term" in question_text
        or "go terms" in question_text
        or "gene ontology" in question_text
        or "biological process" in question_text
        or "molecular function" in question_text
        or "cellular component" in question_text
    )

    mentions_kegg = (
        "kegg" in question_text
    )

    mentions_gsea = (
        "gsea" in question_text
        or "gene set enrichment analysis" in question_text
    )

    mentions_pathways = (
        "pathway" in question_text
        or "pathways" in question_text
    )

    # --------------------------------------------------------
    # Generic pathway question
    # --------------------------------------------------------
    # Do not assume GO, KEGG, or GSEA when no specific gene
    # is being queried.

    if (
        mentions_pathways
        and not mentions_go
        and not mentions_kegg
        and not mentions_gsea
        and not has_gene
    ):
        request["operation"] = "clarification_required"

    # --------------------------------------------------------
    # Dataset ID
    # --------------------------------------------------------

    dataset_id = request.get("dataset_id")

    if dataset_id not in [None, ""]:

        try:
            request["dataset_id"] = int(dataset_id)

        except (TypeError, ValueError):

            request["dataset_id"] = None

    else:

        request["dataset_id"] = None


    return request

# ============================================================
# CREATE QUERY PLAN
# ============================================================

def generate_query_plan(question):
    """
    Convert a natural-language question into a structured
    database query plan.

    Parameters
    ----------
    question : str
        User's natural-language question.

    Returns
    -------
    dict
        Structured query plan.
    """

    if not question or not question.strip():

        raise ValueError(
            "Question cannot be empty."
        )

    prompt = SYSTEM_PROMPT + """

User question:

""" + question.strip()

    try:
        response = generate_response(prompt)

    except Exception as e:

        raise RuntimeError(
            f"Failed to generate query plan: {str(e)}"
        )

    cleaned = clean_json_response(response)

    try:

        request = json.loads(cleaned)

    except json.JSONDecodeError as e:

        raise ValueError(
            f"Could not parse LLM JSON response: {e}"
        )

    return validate_request(request)


# ============================================================
# SIMPLE QUESTION TEST
# ============================================================

def test_query_planner(question):
    """
    Test the query planner and print the generated plan.
    """

    print("=" * 60)
    print("COVID-19 Transcriptomics Chatbot")
    print("Query Planner Test")
    print("=" * 60)

    print("\nQuestion:")
    print(question)

    try:

        result = generate_query_plan(question)

        print("\nGenerated query plan:")

        print(
            json.dumps(
                result,
                indent=4
            )
        )

        return result

    except Exception as e:

        print("\nERROR:")
        print(str(e))

        return None


# ============================================================
# RUN DIRECTLY
# ============================================================

if __name__ == "__main__":

    test_questions = [
        "What is TP53?",
        "Which genes are significantly upregulated in Severe COVID?",
        "Show me genes in the blue WGCNA module",
        "Which pathways are enriched in Mild vs Healthy?",
        "Show GO enrichment for Severe COVID",
    ]

    for question in test_questions:

        test_query_planner(question)

        print("\n")
