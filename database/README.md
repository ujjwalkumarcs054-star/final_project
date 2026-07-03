# Database Architecture & Vector Ingestion

Hey team, we've set up the core data pipeline for the DBT Scheme Chatbot here. 

## Folder Structure
* **/table schema**: Contains the 19 SQL files for the structured relational tables (departments, onboarding, payments, etc.).
* **/vector embedding**: Contains the unstructured PDF scheme manuals, the text extraction scripts, and the vector ingestion logic.

## Important Notes for the AI Team
* The vectors are generated using the `all-MiniLM-L6-v2` embedding model. Make sure you use this exact model for user queries to avoid dimension mismatches in pgvector.
* Vector Storage: The unstructured PDF data is stored in the **dbt_schemes.scheme_pdf_chunks** table. This table contains only the raw text chunks and their vector embeddings.