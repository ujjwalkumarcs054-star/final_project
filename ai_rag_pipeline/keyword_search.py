"""
Keyword-based search over the pre-chunked scheme documents.

Given a query, this:
 1. Pulls out meaningful keywords (stopwords removed)
 2. Scores every chunk in documents.json by how often those keywords
    appear, weighted so RARE/specific words count more than words that
    show up in almost every chunk (e.g. "scheme", "department", "tripura")
 3. For the best-matching chunks, pulls out only the individual
    sentences that actually contain a matched keyword, cleaned up
 4. Returns a short, clean list of results ready to display or serve via API
"""

import difflib
import json
import math
import os
import re

STOPWORDS = set("""
a about above after again against all am an and any are aren't as at be
because been before being below between both but by can't cannot could
couldn't did didn't do does doesn't doing don't down during each few for
from further had hadn't has hasn't have haven't having he he'd he'll he's
her here here's hers herself him himself his how how's i i'd i'll i'm i've
if in into is isn't it it's its itself let's me more most mustn't my
myself no nor not of off on once only or other ought our ours ourselves
out over own same shan't she she'd she'll she's should shouldn't so some
such than that that's the their theirs them themselves then there there's
these they they'd they'll they're they've this those through to too under
until up very was wasn't we we'd we'll we're we've were weren't what
what's when when's where where's which while who who's whom why why's
with won't would wouldn't you you'd you'll you're you've your yours
yourself yourselves what is are can how do does give me tell about
""".split())

# Words that are technically meaningful but appear in almost every scheme
# document, so on their own they shouldn't drive the ranking much.
GENERIC_DOMAIN_WORDS = set("""
scheme schemes department government tripura page district office
application form details manual citizen portal welfare
rupee rupees amount amounts fund funds payment payments
""".split())

# Path to documents.json lives at the repo root, one level above this file
DEFAULT_DOCUMENTS_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..",
    "documents.json"
)


def tokenize(text):
    """Lowercase, strip punctuation, drop stopwords/short words.

    For underscore-joined text (e.g. 'e_rupee' or 'BoardingHouseStipend_
    eRupi'), produce BOTH the split version ('e', 'rupee') and the
    joined version ('erupee') as tokens, so matching works regardless
    of which form the person or the source document used."""

    text = text.lower()

    split_form = re.sub(r"[^a-z0-9\s]", " ", text.replace("_", " "))
    joined_form = re.sub(r"[^a-z0-9\s]", " ", text.replace("_", ""))

    words = set(split_form.split()) | set(joined_form.split())

    return [w for w in words if w not in STOPWORDS and len(w) > 2]


def clean_text(text):
    """Strip common PDF-extraction artifacts so results read cleanly."""

    # Remove "Page X of Y" style markers
    text = re.sub(r"Page\s+\d+\s+of\s+\d+", " ", text, flags=re.IGNORECASE)

    # Collapse repeated whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def split_sentences(text):
    """Very simple sentence splitter (good enough for scheme PDFs)."""
    sentences = re.split(r"(?<=[.!?])\s+", text)
    return [s.strip() for s in sentences if s.strip() and len(s.strip()) > 3]


class KeywordSearch:

    def __init__(self, documents_path=None):
        self.documents_path = documents_path or DEFAULT_DOCUMENTS_PATH
        self.documents = self._load_documents()
        self.idf = self._build_idf()
        self.vocab = self._build_vocab()

    def _load_documents(self):
        if not os.path.exists(self.documents_path):
            return []

        with open(self.documents_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _build_vocab(self):
        """Specific/meaningful words worth fuzzy-matching against.
        Excludes generic filler words so typos don't get 'corrected'
        into something unhelpful like 'scheme'."""

        n_docs = len(self.documents)

        if n_docs == 0:
            return set()

        vocab = set()

        for token, df in self.idf.items():
            # Skip words that appear in most documents (too generic to
            # be a useful fuzzy-match target) and the generic list itself
            if token in GENERIC_DOMAIN_WORDS:
                continue

            vocab.add(token)

        return vocab

    def _expand_keywords(self, keywords):
        """If a keyword has no exact presence in the vocabulary, try to
        find a close spelling match (e.g. 'erupee' -> 'erupi') so small
        typos or near-miss spellings still surface the right results.

        Uses a blend of overall string similarity AND shared prefix
        length, since near-miss domain terms (erupee/erupi, bording/
        boarding) usually share their beginning letters."""

        expanded = set(keywords)

        for kw in keywords:
            if kw in self.vocab:
                continue  # exact term exists, no need to guess

            best_candidate = None
            best_score = 0.0

            for candidate in self.vocab:
                ratio = difflib.SequenceMatcher(None, kw, candidate).ratio()

                prefix_len = len(os.path.commonprefix([kw, candidate]))
                prefix_score = prefix_len / max(len(kw), len(candidate))

                combined = (ratio * 0.6) + (prefix_score * 0.4)

                if combined > best_score:
                    best_score = combined
                    best_candidate = candidate

            if best_candidate and best_score >= 0.55:
                expanded.add(best_candidate)

        return expanded

    def _build_idf(self):
        """Inverse-document-frequency: words that appear in almost every
        chunk get a low weight; rare, specific words get a high weight."""

        n_docs = len(self.documents)

        if n_docs == 0:
            return {}

        doc_freq = {}

        for doc in self.documents:
            tokens = set(tokenize(doc["chunk_text"]))
            tokens |= set(tokenize(doc["scheme_name"]))

            for token in tokens:
                doc_freq[token] = doc_freq.get(token, 0) + 1

        idf = {}

        for token, df in doc_freq.items():
            idf[token] = math.log((n_docs + 1) / (df + 1)) + 1

            if token in GENERIC_DOMAIN_WORDS:
                idf[token] *= 0.15  # heavily downweight generic domain words

        return idf

    def _keyword_weight(self, keyword):
        return self.idf.get(keyword, 1.0)

    def search(self, query, top_k=3, sentences_per_chunk=3):
        """Return the top_k chunks most relevant to query, each trimmed
        down to just the sentences that contain the matched keywords."""

        keywords = self._expand_keywords(tokenize(query))

        if not keywords or not self.documents:
            return []

        scored = []

        for doc in self.documents:
            content_lower = doc["chunk_text"].lower()
            scheme_lower = doc["scheme_name"].lower()

            score = 0.0
            matched_keywords = set()

            for kw in keywords:
                weight = self._keyword_weight(kw)
                occurrences = content_lower.count(kw)

                if occurrences:
                    score += occurrences * weight
                    matched_keywords.add(kw)

                if kw in scheme_lower:
                    score += 5 * weight  # scheme name match is a strong signal
                    matched_keywords.add(kw)

            if score > 0:
                scored.append({
                    "score": round(score, 2),
                    "scheme_name": doc["scheme_name"],
                    "file_name": doc["file_name"],
                    "chunk_text": doc["chunk_text"],
                    "matched_keywords": sorted(matched_keywords),
                })

        scored.sort(key=lambda r: r["score"], reverse=True)
        top_results = scored[:top_k]

        for result in top_results:
            cleaned = clean_text(result["chunk_text"])
            sentences = split_sentences(cleaned)
            scored_sentences = []

            for sentence in sentences:
                s_lower = sentence.lower()
                s_score = sum(
                    s_lower.count(kw)
                    for kw in result["matched_keywords"]
                )

                if s_score > 0:
                    scored_sentences.append((s_score, sentence))

            scored_sentences.sort(key=lambda x: x[0], reverse=True)

            preview_sentences = [
                s for _, s in scored_sentences[:sentences_per_chunk]
            ]

            if not preview_sentences:
                preview_sentences = sentences[:sentences_per_chunk]

            result["relevant_sentences"] = preview_sentences
            result.pop("chunk_text", None)  # keep responses short

        return top_results

    def search_full_schemes(self, query, top_schemes=1):
        """Find the best-matching SCHEME (not just chunk) for the query,
        then return the complete stitched-together text of every chunk
        belonging to that scheme, in order. Use this when the person
        wants the entire info on a scheme rather than a short snippet."""

        keywords = self._expand_keywords(tokenize(query))

        if not keywords or not self.documents:
            return []

        # Score every chunk (same weighting as search()), then aggregate
        # the scores per scheme so a scheme with many small matches across
        # its chunks still outranks an unrelated scheme with one lucky hit.
        scheme_scores = {}
        scheme_keywords = {}

        for doc in self.documents:
            content_lower = doc["chunk_text"].lower()
            scheme_lower = doc["scheme_name"].lower()

            chunk_score = 0.0
            matched = set()

            for kw in keywords:
                weight = self._keyword_weight(kw)
                occurrences = content_lower.count(kw)

                if occurrences:
                    chunk_score += occurrences * weight
                    matched.add(kw)

                if kw in scheme_lower:
                    chunk_score += 5 * weight
                    matched.add(kw)

            if chunk_score > 0:
                scheme_name = doc["scheme_name"]
                scheme_scores[scheme_name] = (
                    scheme_scores.get(scheme_name, 0) + chunk_score
                )
                scheme_keywords.setdefault(scheme_name, set()).update(matched)

        if not scheme_scores:
            return []

        ranked_schemes = sorted(
            scheme_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )[:top_schemes]

        results = []

        for scheme_name, total_score in ranked_schemes:
            chunks = [
                doc for doc in self.documents
                if doc["scheme_name"] == scheme_name
            ]

            def chunk_index(doc):
                match = re.search(r"_chunk_(\d+)", doc["file_name"])
                return int(match.group(1)) if match else 0

            chunks.sort(key=chunk_index)

            full_text = " ".join(
                clean_text(c["chunk_text"]) for c in chunks
            )

            results.append({
                "scheme_name": scheme_name,
                "score": round(total_score, 2),
                "matched_keywords": sorted(scheme_keywords[scheme_name]),
                "file_names": [c["file_name"] for c in chunks],
                "chunk_count": len(chunks),
                "full_text": full_text,
            })

        return results


def _print_results(results):
    if not results:
        print("\nNo relevant information found in the scheme documents.")
        return

    print("\n" + "=" * 60)
    print("TOP MATCHES")
    print("=" * 60)

    for i, r in enumerate(results, 1):
        print(f"\n{i}. {r['scheme_name']}")
        print(f"   Source file : {r['file_name']}")
        print(f"   Matched on  : {', '.join(r['matched_keywords'])}")
        print(f"   Score       : {r['score']}")
        print("   Relevant info:")

        for sentence in r["relevant_sentences"]:
            print(f"     - {sentence}")


if __name__ == "__main__":
    searcher = KeywordSearch()

    print(f"Loaded {len(searcher.documents)} chunks.")

    while True:
        query = input("\nSearch (or 'exit'): ").strip()

        if query.lower() == "exit":
            print("Goodbye!")
            break

        if not query:
            continue

        results = searcher.search(query)
        _print_results(results)