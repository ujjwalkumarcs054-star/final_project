import os
import psycopg2
from psycopg2.extras import execute_values
from sentence_transformers import SentenceTransformer
from tqdm import tqdm

# ==========================================
# 1. CONFIGURATION
# ==========================================
EXTRACTED_FOLDER = "Extracted_Schemes"  # Ensure this matches the output folder from text_extraction.py
DB_CONNECTION_STRING = "postgresql://neondb_owner:npg_hLrkQO4cF2Xg@ep-divine-term-aox99lo8.c-2.ap-southeast-1.aws.neon.tech/neondb?sslmode=require"

# ==========================================
# 2. MAIN INGESTION PIPELINE (Vanilla RAG)
# ==========================================
def run_ingestion():
    if not os.path.exists(EXTRACTED_FOLDER):
        print(f"❌ Error: '{EXTRACTED_FOLDER}' folder not found.")
        return

    print("🔄 Loading AI Embedding Model (all-MiniLM-L6-v2)...")
    embedding_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

    print("🔌 Connecting to Neon Database...")
    try:
        conn = psycopg2.connect(DB_CONNECTION_STRING)
        cursor = conn.cursor()
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return

    txt_files = [f for f in os.listdir(EXTRACTED_FOLDER) if f.endswith('.txt')]
    print(f"📂 Found {len(txt_files)} text files ready for vectorization.\n")
    print("-" * 50)

    insert_data = []

    # Process each chunk with a progress bar
    for filename in tqdm(txt_files, desc="🧠 Vectorizing Chunks"):
        file_path = os.path.join(EXTRACTED_FOLDER, filename)
        
        with open(file_path, "r", encoding="utf-8") as f:
            full_text = f.read().strip()

        if not full_text:
            continue

        # Split the document by the markdown header our LLM generated
        # This safely separates multiple schemes stored in a single file
        blocks = full_text.split("**Scheme Name:**")

        for block in blocks:
            clean_block = block.strip()
            
            # Skip empty blocks (usually happens before the very first scheme name)
            if not clean_block:
                continue
                
            # The split removes the "**Scheme Name:**" prefix, so we add it back
            # so the embedding model gets the full semantic context.
            reconstructed_text = "**Scheme Name:** " + clean_block
            
            # Extract the actual scheme name for the database column
            # (It's everything on the first line after the split)
            scheme_name = clean_block.split('\n')[0].strip()

            # Generate vector embedding locally
            embedding = embedding_model.encode(reconstructed_text).tolist()

            # Append the 3 variables required for the database
            insert_data.append((scheme_name, reconstructed_text, embedding))

    print("\n" + "-" * 50)
    print(f"🚀 Found {len(insert_data)} distinct schemes inside the {len(txt_files)} files.")
    print(f"🚀 Pushing {len(insert_data)} vectors to Neon Database...")

    if insert_data:
        # Target the newly cleaned table structure
        insert_query = """
            INSERT INTO dbt_schemes.pdf_chunks (scheme_name, chunk_text, embedding)
            VALUES %s;
        """
        try:
            execute_values(cursor, insert_query, insert_data)
            conn.commit()
            print("✅ Database commit successful!")
        except Exception as e:
            conn.rollback()
            print(f"❌ Database insert failed: {e}")
    else:
        print("⚠️ No data prepared for insertion.")

    cursor.close()
    conn.close()
    print("🎯 INGESTION COMPLETE.")

if __name__ == "__main__":
    run_ingestion()