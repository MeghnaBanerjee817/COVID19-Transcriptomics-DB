# ============================================================
# llm.py
# COVID-19 Transcriptomics AI Chatbot
# Ollama LLM Interface
# ============================================================

"""
This module provides the interface between the chatbot
and the local Ollama Large Language Model.

Current configuration:
    Provider : Ollama
    Model    : llama3.1:8b

The model settings are read from config.py.
"""

import requests
import streamlit as st
import time
from chatbot.config import (
    LLM_PROVIDER,
    MODEL_NAME,
    TEMPERATURE,
    MAX_TOKENS
)


# ============================================================
# OLLAMA CONFIGURATION
# ============================================================

OLLAMA_URL = "http://localhost:11434"
# ============================================================
# LLM PROVIDER CONFIGURATION
# ============================================================

try:
    LLM_RUNTIME_PROVIDER = st.secrets["llm"]["PROVIDER"]
except Exception:
    LLM_RUNTIME_PROVIDER = LLM_PROVIDER


# ============================================================
# GEMINI CONFIGURATION
# ============================================================

GEMINI_API_URL = (
    "https://generativelanguage.googleapis.com/"
    "v1beta/models/{model}:generateContent"
)

# ============================================================
# CHECK OLLAMA CONNECTION
# ============================================================

def test_ollama_connection():
    """
    Check whether Ollama is running.

    Returns
    -------
    tuple
        (True, message) if Ollama is available.
        (False, error_message) otherwise.
    """

    try:

        response = requests.get(
            f"{OLLAMA_URL}/api/tags",
            timeout=10
        )

        response.raise_for_status()

        return True, "Ollama connection successful."

    except requests.exceptions.ConnectionError:

        return (
            False,
            "Could not connect to Ollama. "
            "Make sure Ollama is running."
        )

    except requests.exceptions.Timeout:

        return (
            False,
            "Ollama connection timed out."
        )

    except Exception as e:

        return (
            False,
            f"Ollama connection failed: {str(e)}"
        )


# ============================================================
# CHECK MODEL
# ============================================================

def check_model():
    """
    Check whether the configured Ollama model is available.

    Returns
    -------
    tuple
        (True, message) if the model exists.
        (False, error_message) otherwise.
    """

    try:

        response = requests.get(
            f"{OLLAMA_URL}/api/tags",
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        models = data.get("models", [])

        model_names = [
            model.get("name", "")
            for model in models
        ]

        if MODEL_NAME in model_names:

            return (
                True,
                f"Model '{MODEL_NAME}' is available."
            )

        # Sometimes Ollama may return a model name
        # with a slightly different tag representation.

        matching_models = [
            name
            for name in model_names
            if name.split(":")[0] == MODEL_NAME.split(":")[0]
        ]

        if matching_models:

            return (
                True,
                f"Model '{matching_models[0]}' is available."
            )

        return (
            False,
            f"Model '{MODEL_NAME}' was not found in Ollama."
        )

    except Exception as e:

        return (
            False,
            f"Could not check Ollama models: {str(e)}"
        )

# ============================================================
# GENERATE GEMINI RESPONSE
# ============================================================

def generate_gemini_response(
    prompt,
    system_prompt=None
    ):
    """
    Generate a response using the Gemini API.
    """

    try:

        api_key = st.secrets["gemini"]["API_KEY"]
        model = st.secrets["gemini"]["MODEL"]

    except Exception as e:

        raise RuntimeError(
            f"Gemini configuration not found: {str(e)}"
        )

    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {
                        "text": prompt
                    }
                ]
            }
        ],
        "generationConfig": {
            "temperature": TEMPERATURE,
            "maxOutputTokens": MAX_TOKENS
        }
    }

    if system_prompt:

        payload["system_instruction"] = {
            "parts": [
                {
                    "text": system_prompt
                }
            ]
        }

    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key
    }

    url = GEMINI_API_URL.format(
        model=model
    )

    # --------------------------------------------------------
    # Send Gemini request with retry for temporary errors
    # --------------------------------------------------------

    max_retries = 3

    for attempt in range(max_retries + 1):

        try:

            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=120)

            # Retry temporary server/rate-limit errors
            if response.status_code in (408, 429, 500, 502, 503, 504):

                if attempt < max_retries:

                    wait_time = 2 ** attempt

                    time.sleep(wait_time)

                    continue

            response.raise_for_status()

            data = response.json()

            break

        except requests.exceptions.Timeout:

            if attempt < max_retries:

                wait_time = 2 ** attempt

                time.sleep(wait_time)

                continue

            raise RuntimeError(
                "Gemini request timed out after multiple attempts.")

        except requests.exceptions.HTTPError as e:

            error_detail = ""

            try:
                error_detail = response.text
            except Exception:
                pass

            raise RuntimeError(
                f"Gemini HTTP error: {str(e)} "
                f"{error_detail}")

        except Exception as e:

            raise RuntimeError(
                f"Gemini generation failed: {str(e)}"
            )
            
    candidates = data.get(
        "candidates",
        []
    )

    if not candidates:

        raise RuntimeError(
            "Gemini returned no response candidates."
        )

    parts = (candidates[0].get("content", {}).get("parts", []))

    generated_text = "".join(
        part.get("text", "")
        for part in parts
        if part.get("text")
    )

    if not generated_text.strip():

        raise RuntimeError(
            "Gemini returned an empty response."
        )

    return generated_text.strip()


# ============================================================
# GENERATE RESPONSE
# ============================================================

def generate_response(
    prompt,
    system_prompt=None
    ):
    """
    Send a prompt to the configured LLM.

    Parameters
    ----------
    prompt : str
        User prompt.

    system_prompt : str, optional
        System-level instructions for the model.

    Returns
    -------
    str
        Generated response from the LLM.
    """
    if not prompt or not prompt.strip():

        raise ValueError(
            "Prompt cannot be empty."
        )

    # --------------------------------------------------------
    # Check provider
    # --------------------------------------------------------

    if LLM_RUNTIME_PROVIDER.lower() == "gemini":
        return generate_gemini_response(
            prompt=prompt,
            system_prompt=system_prompt
            )

    elif LLM_RUNTIME_PROVIDER.lower() != "ollama":
        raise ValueError(
            f"Unsupported LLM provider: "
            f"{LLM_RUNTIME_PROVIDER}"
            )
    # --------------------------------------------------------
    # Build request
    # --------------------------------------------------------

    payload = {

        "model": MODEL_NAME,

        "prompt": prompt,

        "stream": False,

        "options": {

            "temperature": TEMPERATURE,

            "num_predict": MAX_TOKENS
        }
    }

    # Add system prompt if supplied

    if system_prompt:

        payload["system"] = system_prompt

    # --------------------------------------------------------
    # Send request
    # --------------------------------------------------------

    try:

        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json=payload,
            timeout=300
        )

        response.raise_for_status()

        data = response.json()

        generated_text = data.get(
            "response",
            ""
        )

        if not generated_text:

            raise RuntimeError(
                "Ollama returned an empty response."
            )

        return generated_text.strip()

    except requests.exceptions.ConnectionError:

        raise RuntimeError(
            "Could not connect to Ollama. "
            "Please make sure Ollama is running."
        )

    except requests.exceptions.Timeout:

        raise RuntimeError(
            "Ollama request timed out."
        )

    except requests.exceptions.HTTPError as e:

        raise RuntimeError(
            f"Ollama HTTP error: {str(e)}"
        )

    except Exception as e:

        raise RuntimeError(
            f"LLM generation failed: {str(e)}"
        )


# ============================================================
# SIMPLE CHAT FUNCTION
# ============================================================

def chat(
    user_message,
    system_prompt=None
):
    """
    Simple wrapper around generate_response().

    This function will later be used by the
    Streamlit chatbot interface.
    """

    return generate_response(
        prompt=user_message,
        system_prompt=system_prompt
    )


# ============================================================
# DATABASE CHATBOT SYSTEM PROMPT
# ============================================================

DATABASE_SYSTEM_PROMPT = """
You are an AI assistant for a COVID-19 Transcriptomics Database.

Your role is to help users understand and query information
stored in the database.

The database contains information about:

- Genes
- Gene annotations
- Datasets
- Samples
- Differential expression
- WGCNA modules
- Hub genes
- GO enrichment
- KEGG pathways
- GSEA results
- Database plots

IMPORTANT RULES:

1. Answer questions using ONLY the database information
   provided to you.

2. Do not invent database results.

3. Do not invent gene expression values, p-values,
   pathways, datasets, comparisons, GO terms, or biological
   findings.

4. Treat the provided database result as the source of truth.

5. Report database values accurately.

6. NEVER guess or miscount the number of records.
   If the database result contains multiple rows, count the
   rows carefully before stating how many results were found.

7. Do not say that information is unavailable if that
   information is explicitly present in the database result.

8. If the database result contains columns such as:
   dataset_id, comparison, ontology, padj, qvalue, min_padj,
   or min_qvalue, use those values when they are relevant
   to the user's question.

9. For grouped GO results, each row represents a unique
   GO term. Preserve the grouping and do not recreate
   duplicate GO terms.

10. When discussing GO terms, clearly distinguish between:
    - the GO term name
    - ontology
    - dataset(s)
    - comparison(s)
    - statistical values such as padj or qvalue

11. Do not call a result statistically significant unless
    the supplied statistical value supports that statement
    and an appropriate significance threshold is available.

12. Distinguish between:
    - differential expression
    - pathway association
    - GO enrichment
    - KEGG enrichment
    - GSEA
    - WGCNA module membership
    - hub-gene status

13. Do not claim that correlation implies causation.

14. Do not add biological interpretations that are not
    supported by the database result.

15. When biological interpretation is appropriate, keep it
    concise and clearly distinguish it from the database
    result.

16. If the database information is insufficient to answer
    the question, say so explicitly.

17. If the database returns no matching records, clearly
    state that no matching records were found.

18. Keep responses concise but scientifically informative.

19. When the user asks for a list, provide the relevant
    database records rather than replacing them with a
    broad general summary.

20. Never claim that a field is absent from the database
    when that field is visible in the supplied result.
"""


# ============================================================
# DATABASE QUESTION HELPER
# ============================================================

def answer_database_question(
    question,
    database_context
):
    """
    Generate an answer to a biological database question.

    Parameters
    ----------
    question : str
        User's natural-language question.

    database_context : str
        Information retrieved from PostgreSQL.

    Returns
    -------
    str
        LLM-generated answer.
    """

    if not question or not question.strip():

        raise ValueError(
            "Question cannot be empty."
        )

    if database_context is None:

        database_context = ""

    prompt = f"""
User question:

{question}


Database information:

{database_context}


Instructions:

Answer the user's question using ONLY the
database information provided above.

If the database information is insufficient,
say so explicitly.

Do not invent values or biological findings.

Explain the result clearly and scientifically.
"""

    return generate_response(
        prompt=prompt,
        system_prompt=DATABASE_SYSTEM_PROMPT
    )


# ============================================================
# TEST LLM
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("COVID-19 Transcriptomics AI Chatbot")
    print("LLM Connection Test")
    print("=" * 60)

    print()

    # --------------------------------------------------------
    # Test Ollama
    # --------------------------------------------------------

    print("Testing Ollama connection...")

    success, message = test_ollama_connection()

    if success:

        print("[OK]", message)

    else:

        print("[ERROR]", message)

        print()
        print("Make sure Ollama is running.")

        raise SystemExit(1)

    # --------------------------------------------------------
    # Test model
    # --------------------------------------------------------

    print()
    print("Checking configured model...")

    success, message = check_model()

    if success:

        print("[OK]", message)

    else:

        print("[ERROR]", message)

        print()
        print(
            f"Please make sure the model "
            f"'{MODEL_NAME}' is installed."
        )

        raise SystemExit(1)

    # --------------------------------------------------------
    # Test generation
    # --------------------------------------------------------

    print()
    print("Testing LLM response...")
    print()

    try:

        response = generate_response(
            "Explain in one sentence what "
            "RNA-seq differential expression means."
        )

        print("LLM response:")
        print("-" * 60)
        print(response)
        print("-" * 60)

        print()
        print("=" * 60)
        print("LLM test completed successfully.")
        print("=" * 60)

    except Exception as e:

        print()
        print("[ERROR]")
        print(str(e))
