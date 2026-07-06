"""
Semantic RAG: FAISS (Ollama nomic-embed-text embeddings) + Ollama llama3.

Fully local — no API key needed, but requires 'ollama serve' running
with both models pulled:

    ollama pull nomic-embed-text
    ollama pull llama3

If Ollama isn't running, a model isn't pulled, or the index/embedding
files don't exist yet, __init__ raises and the caller (app.py) is
expected to catch that and fall back to keyword search.
"""

import os
import re
import json

import numpy as np
import faiss
import ollama

EMBED_MODEL = "nomic-embed-text"
LLM_MODEL = "llama3"

FAISS_K = 10
TOP_K = 5

DOCUMENTS_FILE = "documents.json"
FAISS_INDEX_FILE = "faiss_index.bin"

# Generic words that appear in almost every question about "a scheme"
# and therefore carry no distinguishing search signal on their own.
GENERIC_DOMAIN_WORDS = {
    "scheme", "schemes", "eligibility", "eligible", "document", "documents",
    "benefit", "benefits", "apply", "application", "amount", "form",
    "what", "is", "the", "for", "of", "its", "it", "that", "this",
    "how", "do", "i", "does", "are", "can", "get", "a", "an", "to",
    "about", "tell", "me",
}

_CHUNK_NUMBER_PATTERN = re.compile(r"_chunk_(\d+)\.txt$")

PROMPT_RULES = """You are an AI-powered Government Scheme Assistant.

Rules:
1. Use ONLY the provided context.
2. Never invent information.
3. If information is unavailable, reply:
Information not found in the provided documents.
4. Mention scheme names whenever possible.
5. Use bullet points when appropriate.

Context:
{context}

Question:
{question}

Answer:
"""


def tokenize(text):
    return re.findall(r"[a-zA-Z]+", text.lower())


class SemanticRAGSystem:

    def __init__(self, base_dir=None):

        base_dir = base_dir or os.path.dirname(os.path.abspath(__file__))

        documents_path = os.path.join(base_dir, DOCUMENTS_FILE)
        index_path = os.path.join(base_dir, FAISS_INDEX_FILE)

        if not os.path.exists(documents_path):
            raise FileNotFoundError(
                f"{documents_path} not found. Run embed_chunks.py first."
            )

        if not os.path.exists(index_path):
            raise FileNotFoundError(
                f"{index_path} not found. Run build_faiss_index.py first."
            )

        # Fail fast if Ollama isn't reachable or models aren't pulled,
        # rather than discovering it on the first real request.
        try:
            available = {m["model"] for m in ollama.list().get("models", [])}
        except Exception as e:
            raise RuntimeError(
                f"Cannot reach Ollama (is 'ollama serve' running?): {e}"
            )

        def _has_model(name):
            return any(m == name or m.startswith(name + ":") for m in available)

        if not _has_model(EMBED_MODEL):
            raise RuntimeError(
                f"Ollama model '{EMBED_MODEL}' not found. "
                f"Run: ollama pull {EMBED_MODEL}"
            )

        if not _has_model(LLM_MODEL):
            raise RuntimeError(
                f"Ollama model '{LLM_MODEL}' not found. "
                f"Run: ollama pull {LLM_MODEL}"
            )

        with open(documents_path, "r", encoding="utf-8") as f:
            self.documents = json.load(f)

        self.index = faiss.read_index(index_path)

        # Catches the index/document ordering bug immediately instead
        # of silently returning wrong results for every query.
        if self.index.ntotal != len(self.documents):
            raise RuntimeError(
                f"Index/document count mismatch: {self.index.ntotal} "
                f"vectors vs {len(self.documents)} documents in "
                f"{DOCUMENTS_FILE}. Rebuild faiss_index.bin, and make "
                f"sure embeddings were generated with the same model "
                f"(nomic-embed-text) that built this index."
            )

    def _is_followup_question(self, question):
        """Same heuristic as the keyword system: if barely any specific
        (non-generic) keywords remain, this is a vague follow-up like
        'its eligibility' that needs the previous scheme folded in."""

        keywords = set(tokenize(question))
        specific = keywords - GENERIC_DOMAIN_WORDS

        return len(specific) <= 1

    def _chunk_number(self, file_name):
        match = _CHUNK_NUMBER_PATTERN.search(file_name)
        return int(match.group(1)) if match else 0

    def _get_scheme_chunks(self, scheme_name):
        """All chunks belonging to a given scheme, in original order."""

        matched = [
            d for d in self.documents
            if d["scheme_name"] == scheme_name
        ]

        matched.sort(key=lambda d: self._chunk_number(d["file_name"]))

        return matched

    def _embed(self, text):
        response = ollama.embeddings(model=EMBED_MODEL, prompt=text)
        return response["embedding"]

    def _search(self, query, k=FAISS_K):

        query_embedding = np.array(
            [self._embed(query)],
            dtype="float32"
        )
        faiss.normalize_L2(query_embedding)

        scores, indices = self.index.search(query_embedding, k)

        results = []

        for score, idx in zip(scores[0], indices[0]):

            if idx == -1:
                continue

            doc = self.documents[idx]

            results.append({
                "score": float(score),
                "scheme_name": doc["scheme_name"],
                "file_name": doc["file_name"],
                "chunk_text": doc["chunk_text"],
            })

        # IndexFlatL2 = squared distance, lower is more similar. FAISS
        # already returns ascending order; sorting explicitly here just
        # guards against that assumption ever changing.
        results.sort(key=lambda x: x["score"])

        return results

    def _ask_llm(self, context, question):

        prompt = PROMPT_RULES.format(context=context, question=question)

        response = ollama.generate(
            model=LLM_MODEL,
            prompt=prompt
        )

        return response["response"].strip()

    def generate_answer(self, question, previous_scheme=None):

        # --- FOLLOW-UP HANDLING ---
        # Folding the scheme name into the embedding query text isn't
        # reliable — the embedding model doesn't weight a proper noun
        # like a scheme name strongly enough against a generic phrase
        # like "what documents are needed", so vector search can surface
        # chunks from an entirely different scheme instead.
        #
        # Fix: for follow-ups, skip vector search entirely and gather
        # every chunk of previous_scheme directly (same approach the
        # keyword-search fallback already uses successfully), then let
        # the LLM answer from that guaranteed-correct context.
        if previous_scheme and self._is_followup_question(question):

            scheme_chunks = self._get_scheme_chunks(previous_scheme)

            if scheme_chunks:

                context = f"Scheme Name: {previous_scheme}\n"
                context += "\n".join(
                    c["chunk_text"] for c in scheme_chunks
                )
                context += "\n\n"

                answer_text = self._ask_llm(context, question)

                return {
                    "answer_text": answer_text,
                    "sources": [
                        {
                            "scheme_name": previous_scheme,
                            "file_name": c["file_name"],
                            "score": None,
                        }
                        for c in scheme_chunks
                    ],
                    "context_scheme": previous_scheme,
                }

            # previous_scheme not found among documents (renamed/typo'd)
            # — fall through to a normal fresh search below.

        # --- NORMAL (FRESH) SEARCH ---
        results = self._search(question, k=FAISS_K)

        if not results:
            return {
                "answer_text": (
                    "I couldn't find relevant information for your "
                    "query in the scheme documents."
                ),
                "sources": [],
                "context_scheme": previous_scheme,
            }

        top_results = results[:TOP_K]

        context = ""

        for result in top_results:
            context += f"Scheme Name: {result['scheme_name']}\n"
            context += result["chunk_text"]
            context += "\n\n"

        answer_text = self._ask_llm(context, question)

        return {
            "answer_text": answer_text,
            "sources": [
                {
                    "scheme_name": r["scheme_name"],
                    "file_name": r["file_name"],
                    "score": r["score"],
                }
                for r in top_results
            ],
            "context_scheme": top_results[0]["scheme_name"],
        }