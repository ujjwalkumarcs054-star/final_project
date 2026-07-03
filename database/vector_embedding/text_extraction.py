import os
import re
import pdfplumber
import docx
import pytesseract
from pdf2image import convert_from_path
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from tqdm import tqdm

# ==========================================
# 1. CONFIGURATION
# ==========================================
DOCUMENT_FOLDER = "Schemes"
OUTPUT_FOLDER = "Extracted_Schemes"  # Changed from Chunks since it's 1 clean file per scheme

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

print("⚡ Initializing Groq Client for Extraction...")
# Ensure your GROQ_API_KEY is set in your terminal environment variable
llm = ChatGroq(
    model_name="llama-3.1-8b-instant",
    temperature=0.0  # Set to 0.0 to guarantee strict factual extraction without creativity
)

# ==========================================
# 2. DOCUMENT EXTRACTION ENGINE (Dual-Pass)
# ==========================================
def extract_pdf(file_path):
    """Dual-Pass Extractor: Uses digital text first, falls back to OCR for scanned pages."""
    full_text = []
    filename = os.path.basename(file_path)
    
    with pdfplumber.open(file_path) as pdf:
        for i, page in enumerate(pdf.pages):
            text = page.extract_text(layout=False)
            
            # Vision Fallback (If page text is non-existent or corrupted)
            if not text or len(text.strip()) < 10:
                print(f"   👁️ Vision fallback triggered for {filename} (Page {i+1})")
                try:
                    images = convert_from_path(file_path, first_page=i+1, last_page=i+1)
                    if images:
                        text = pytesseract.image_to_string(images[0])
                except Exception as e:
                    print(f"   ❌ Vision Error on {filename} (Page {i+1}): {e}")
            
            if text:
                text = re.sub(r'[ \t]+', ' ', text)
                full_text.append(text)
                
    return "\n\n".join(full_text)

def extract_docx(file_path):
    """Extracts text from DOCX files keeping paragraph breaks."""
    doc = docx.Document(file_path)
    full_text = [para.text.strip() for para in doc.paragraphs if para.text.strip()]
    return "\n\n".join(full_text)

# ==========================================
# 3. LLM DATA EXTRACTION PROMPT
# ==========================================
def run_llm_extraction(raw_text):
    """Sends raw text to Groq to generate a dense, structured fact sheet."""
    system_prompt = (
        "You are a precise, highly rigid data extraction AI working for a government DBT platform.\n"
        "Your sole purpose is to read unstructured scheme rulebooks and extract the critical facts into a strict checklist.\n\n"
        "CRITICAL RULES:\n"
        "1. DO NOT write conversational text, introductory paragraphs, greeting or conclusions.\n"
        "2. DO NOT invent, assume, or extrapolate any information.\n"
        "3. You MUST capture every single numerical figure (rupee amounts, age limits, percentages, deadlines).\n"
        "4. You MUST capture every edge case, restriction, or exception (who is explicitly NOT eligible).\n"
        "5. Keep the total output dense and descriptive, optimized to fit within 350-400 words.\n"
        "6. If a category below is not explicitly found in the text, output 'Not Specified'.\n\n"
        "REQUIRED OUTPUT FORMAT:\n"
        "**Scheme Name:** [Exact official name of the scheme]\n"
        "**Department:** [Managing ministry or department]\n"
        "**Target Demographic:** [e.g., SC/ST, minority communities, female students, small farmers]\n"
        "**Financial Benefits:** [List all specific payouts, stipends, sub-allocations, or financial brackets]\n"
        "**Core Eligibility Rules:**\n"
        "- [Rule 1]\n"
        "- [Rule 2]\n"
        "**Exceptions & Ineligibility:**\n"
        "- [List anyone explicitly excluded from the scheme, income ceilings, or disqualifying clauses]\n"
        "**Required Documents:**\n"
        "- [List all certificates, Aadhaar linkages, income certificates required]"
    )

    prompt_template = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("user", "Extract data from this raw document text:\n\n{document_text}")
    ])
    
    chain = prompt_template | llm
    response = chain.invoke({"document_text": raw_text})
    return response.content

# ==========================================
# 4. MAIN WORKFLOW PIPELINE
# ==========================================
def run_pipeline():
    if not os.path.exists(DOCUMENT_FOLDER):
        print(f"❌ Folder '{DOCUMENT_FOLDER}' not found.")
        return

    files = [f for f in os.listdir(DOCUMENT_FOLDER) if f.lower().endswith(('.pdf', '.docx'))]
    print(f"📂 Found {len(files)} documents to process.")
    print(f"📥 High-density summaries will be saved to '{OUTPUT_FOLDER}/'\n")
    print("-" * 60)

    for filename in files:
        file_path = os.path.join(DOCUMENT_FOLDER, filename)
        safe_base_name = os.path.splitext(filename)[0].replace(" ", "_")
        output_filename = f"{safe_base_name}_extracted.txt"
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)

        if os.path.exists(output_path):
            print(f"⏩ Skipping {filename} (Already extracted).")
            continue

        print(f"📖 Processing: {filename}")
        
        try:
            # 1. Extract raw string data
            if filename.lower().endswith('.pdf'):
                combined_text = extract_pdf(file_path)
            elif filename.lower().endswith('.docx'):
                combined_text = extract_docx(file_path)

            if not combined_text or not combined_text.strip():
                print(f"⚠️ Warning: {filename} is completely unreadable. Skipping.")
                continue

            # 2. Let Groq compress and structure the data
            print("🧠 Running Groq Structured Extraction...")
            dense_summary = run_llm_extraction(combined_text)

            # 3. Save exactly 1 file per scheme
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(dense_summary)
            
            print(f"✅ Successfully written -> {output_filename}\n")
            
        except Exception as e:
            print(f"❌ Error processing {filename}: {e}\n")

    print("-" * 60)
    print("🎯 EXTRACTION AND COMPRESSION PROCESS COMPLETE.")

if __name__ == "__main__":
    run_pipeline()