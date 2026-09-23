from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

import os
import tempfile
import streamlit as st

# ============================================================
# Google Drive configuration
# ============================================================

SERVICE_ACCOUNT_FILE = (
    r"C:\COVID19_Transcriptomics_DB"
    r"\covid19-transcriptomics-db-a67a5a0acabe.json"
)

SCOPES = [
    "https://www.googleapis.com/auth/drive.readonly"
]


# ============================================================
# Create Google Drive service
# ============================================================

def get_drive_service():

    # --------------------------------------------------------
    # Streamlit Cloud / Streamlit Secrets
    # --------------------------------------------------------

    try:

        if "google_service_account" in st.secrets:

            credentials = (
                service_account.Credentials
                .from_service_account_info(
                    dict(st.secrets["google_service_account"]),
                    scopes=SCOPES
                )
            )

        # ----------------------------------------------------
        # Local development
        # ----------------------------------------------------

        else:

            credentials = (
                service_account.Credentials
                .from_service_account_file(
                    SERVICE_ACCOUNT_FILE,
                    scopes=SCOPES
                )
            )

    except FileNotFoundError:

        # If no Streamlit secrets file exists locally,
        # fall back to the local JSON service-account file.

        credentials = (
            service_account.Credentials
            .from_service_account_file(
                SERVICE_ACCOUNT_FILE,
                scopes=SCOPES
            )
        )

    service = build(
        "drive",
        "v3",
        credentials=credentials
    )

    return service


# ============================================================
# Find a file/folder by name
# ============================================================

def find_item(service, name, parent_id=None, folder_only=False):

    # --------------------------------------------------------
    # Build query
    # --------------------------------------------------------

    conditions = [
        f"name='{name}'",
        "trashed=false"
    ]

    # If a parent is supplied, search inside that folder.
    # Otherwise search the service account's accessible Drive
    # files without assuming they are in its own root.
    if parent_id:

        conditions.append(
            f"'{parent_id}' in parents"
        )

    if folder_only:

        conditions.append(
            "mimeType='application/vnd.google-apps.folder'"
        )

    query = " and ".join(conditions)

    results = service.files().list(
        q=query,
        spaces="drive",
        fields="files(id,name,mimeType,size,parents)",
        pageSize=100
    ).execute()

    files = results.get("files", [])

    if not files:

        return None

    return files[0]


# ============================================================
# Find a file by its path inside Google Drive
# ============================================================

def find_drive_file(file_path):

    service = get_drive_service()

    # --------------------------------------------------------
    # Clean path
    # --------------------------------------------------------

    file_path = file_path.strip("/\\")

    parts = (
        file_path
        .replace("\\", "/")
        .split("/")
    )

    current_parent_id = None
    current_item = None

    # --------------------------------------------------------
    # Walk through folders
    # --------------------------------------------------------

    for index, part in enumerate(parts):

        is_last = index == len(parts) - 1

        current_item = find_item(
            service=service,
            name=part,
            parent_id=current_parent_id,
            folder_only=not is_last
        )

        if current_item is None:

            return None

        current_parent_id = current_item["id"]

    return current_item


# ============================================================
# Download Google Drive file to temporary local file
# ============================================================

def download_drive_file(file_path):

    service = get_drive_service()

    file_info = find_drive_file(file_path)

    if file_info is None:

        raise FileNotFoundError(
            f"Google Drive file not found: {file_path}"
        )

    file_id = file_info["id"]

    request = service.files().get_media(
        fileId=file_id
    )

    extension = os.path.splitext(file_path)[1]

    temp_file = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=extension
    )

    temp_path = temp_file.name

    with temp_file:

        downloader = MediaIoBaseDownload(
            temp_file,
            request
        )

        done = False

        while not done:

            status, done = downloader.next_chunk()

    return temp_path
