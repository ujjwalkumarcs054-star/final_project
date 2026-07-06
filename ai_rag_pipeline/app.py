"""
Flask API wrapper for RAG pipeline
Serves on port 8000
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import logging

from keyword_search import KeywordSearch

app = Flask(__name__)
CORS(app)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


import re

SECTION_KEYWORDS = [
    'Department:', 'Scheme:', 'Description:', 'Workflow:',
    'Payment Calculation:', 'Assisted Mode Application Form:',
    'Application Form:', 'Supporting Documents:', 'Eligibility:',
    'Benefits:', 'Documents Required:', 'Instalment:', 'Amount:'
]

# Longest keywords first, so e.g. "Assisted Mode Application Form:" is
# matched whole rather than being caught by the shorter "Application Form:"
_SECTION_PATTERN = re.compile(
    '(' + '|'.join(re.escape(k) for k in sorted(SECTION_KEYWORDS, key=len, reverse=True)) + ')'
)


# Bullet-like characters seen in the source PDFs, including private-use-area
# leftovers from Wingdings/Symbol fonts that don't convert cleanly to text
# (e.g. \uf0b7 is a common "bullet point" glyph from Word/PDF exports).
_BULLET_PATTERN = re.compile(
    r'\s*[•\u2022\uf0b7\uf0a7\uf0d8\uf0e0\uf0fc\u25cf\u25aa]\s*'
)


def _format_general(text):
    """Bullets and periodic numbered steps ('1. Maker – X 2. Checker – Y')
    onto their own lines. Safe to use anywhere - won't touch bare numbers
    like 'Rs. 65 No. of days'."""

    text = _BULLET_PATTERN.sub('\n- ', text)
    text = re.sub(r'(?<=[a-zA-Z\)\.])\s+(?=\d{1,2}\.\s[A-Z])', '\n', text)
    return text


def _format_field_list(text):
    """Splits numbered field lists WITHOUT periods, e.g.
    '1 Ration Card No. 2 Name 3 Father's Name' -> one field per line.
    Only safe within an Application Form section, where every number
    genuinely marks a new field."""

    text = _BULLET_PATTERN.sub('\n- ', text)
    text = re.sub(r'(?<!\d)(\d{1,2})\s(?=[A-Z])', r'\n\1. ', text)
    return text


def format_scheme_text(text):
    """Turn a dense wall-of-text scheme description into readable,
    structured sections using the field labels already present in the
    source text (Department:, Description:, Workflow:, etc.)."""

    parts = _SECTION_PATTERN.split(text)

    out = []
    if parts[0].strip():
        out.append(_format_general(parts[0]).strip())

    for i in range(1, len(parts), 2):
        keyword = parts[i]
        content = parts[i + 1] if i + 1 < len(parts) else ''
        label = keyword.rstrip(':')

        out.append(f'\n\n**{label}:**')

        if 'Application Form' in label:
            out.append(_format_field_list(content).strip())
        else:
            out.append(_format_general(content).strip())

    result = '\n'.join(out)
    result = re.sub(r'\n{3,}', '\n\n', result)
    result = re.sub(r'[ \t]+\n', '\n', result)

    return result.strip()


class RAGSystem:
    """Tries semantic search (FAISS + Gemini) first; falls back to
    keyword-based full-text search if semantic RAG isn't set up or
    fails at runtime."""

    def __init__(self):
        self.searcher = KeywordSearch()
        logger.info(
            f"Loaded {len(self.searcher.documents)} chunks "
            f"from {self.searcher.documents_path}"
        )

        self.semantic = None

        try:
            from semantic_search import SemanticRAGSystem
            self.semantic = SemanticRAGSystem()
            logger.info("Semantic RAG (FAISS + Ollama) is active")

        except Exception as e:
            logger.warning(
                f"Semantic RAG not available yet ({e}). "
                f"Falling back to keyword search."
            )

    def search_relevant_chunks(self, question, top_schemes=1):
        """Keyword-match the question against every chunk, find the
        best-matching scheme(s), and return the FULL stitched-together
        text of every chunk belonging to those schemes (in order)."""

        return self.searcher.search_full_schemes(
            question,
            top_schemes=top_schemes
        )

    def _is_followup_question(self, question):
        """A question is treated as a vague follow-up (e.g. 'its
        eligibility', 'what documents for that') if, after removing
        stopwords/generic scheme-portal words, one or fewer specific
        keywords remain. Such a question can't be searched on its own
        merit and should fall back to whatever scheme was just
        discussed."""

        from keyword_search import tokenize, GENERIC_DOMAIN_WORDS

        keywords = set(tokenize(question))
        specific = keywords - GENERIC_DOMAIN_WORDS

        return len(specific) <= 1

    def generate_answer(self, question, previous_scheme=None):
        """Dispatcher: prefer semantic RAG, fall back to keyword search
        on any runtime failure (e.g. Gemini quota/network issue)."""

        if self.semantic is not None:
            try:
                return self.semantic.generate_answer(
                    question,
                    previous_scheme=previous_scheme
                )
            except Exception as e:
                logger.error(
                    f"Semantic RAG failed at runtime ({e}); "
                    f"falling back to keyword search for this request."
                )

        return self._generate_answer_keyword(
            question,
            previous_scheme=previous_scheme
        )

    def _generate_answer_keyword(self, question, previous_scheme=None):
        """Build a full answer from every chunk of the matched scheme(s).

        previous_scheme: the scheme_name last discussed in this
        conversation (if any), passed in by the frontend. Used to
        resolve vague follow-up questions like 'its eligibility' or
        'what documents are needed for that', which have no useful
        keywords of their own to search on.
        """

        if previous_scheme and self._is_followup_question(question):
            followup_result = self.searcher.get_scheme_by_name(previous_scheme)

            if followup_result:
                answer_lines = [
                    f"## {followup_result['scheme_name']}",
                    "",
                    format_scheme_text(followup_result["full_text"]),
                    ""
                ]

                return {
                    "answer_text": "\n".join(answer_lines).strip(),
                    "sources": [{
                        "scheme_name": followup_result["scheme_name"],
                        "file_names": followup_result["file_names"],
                        "chunk_count": followup_result["chunk_count"],
                        "matched_keywords": [],
                        "score": None
                    }],
                    "context_scheme": followup_result["scheme_name"]
                }

        results = self.search_relevant_chunks(question)

        if not results:
            return {
                "answer_text": (
                    "I couldn't find relevant information for your "
                    "query in the scheme documents."
                ),
                "sources": [],
                "context_scheme": previous_scheme
            }

        answer_lines = []

        for result in results:
            answer_lines.append(f"## {result['scheme_name']}")
            answer_lines.append("")
            answer_lines.append(format_scheme_text(result["full_text"]))
            answer_lines.append("")

        return {
            "answer_text": "\n".join(answer_lines).strip(),
            "sources": [
                {
                    "scheme_name": r["scheme_name"],
                    "file_names": r["file_names"],
                    "chunk_count": r["chunk_count"],
                    "matched_keywords": r["matched_keywords"],
                    "score": r["score"]
                }
                for r in results
            ],
            # The frontend should store this and send it back as
            # 'previous_scheme' on the next request, so follow-up
            # questions can be resolved.
            "context_scheme": results[0]["scheme_name"]
        }


# Initialize RAG system
rag_system = RAGSystem()


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""

    return jsonify({
        'status': 'healthy',
        'service': 'RAG Pipeline API',
        'semantic_rag_active': rag_system.semantic is not None,
        'timestamp': datetime.now().isoformat(),
        'chunks_loaded': len(rag_system.searcher.documents)
    }), 200


@app.route('/chat', methods=['POST'])
def chat():
    """Main chat endpoint"""

    try:
        data = request.get_json()

        if not data or 'question' not in data:
            return jsonify({
                'error': 'Question field is required'
            }), 400

        question = data.get(
            'question',
            ''
        ).strip()

        if not question:
            return jsonify({
                'error': 'Question cannot be empty'
            }), 400

        # Optional: the scheme discussed in the previous turn, sent
        # back by the frontend so follow-up questions like "its
        # eligibility" can be resolved without a fresh keyword search.
        previous_scheme = data.get('previous_scheme')

        logger.info(
            f"Processing question: {question[:100]}"
        )

        result = rag_system.generate_answer(
            question,
            previous_scheme=previous_scheme
        )

        return jsonify({
            'question': question,
            'answer': result['answer_text'],
            'sources': result['sources'],
            # Send this back as 'previous_scheme' on the next /chat
            # call to support follow-up questions.
            'context_scheme': result.get('context_scheme'),
            'timestamp': datetime.now().isoformat(),
            'chunks_searched': len(
                rag_system.searcher.documents
            )
        }), 200

    except Exception as e:

        logger.error(
            f"Error processing chat request: {e}"
        )

        return jsonify({
            'error': 'Internal server error',
            'details': str(e)
        }), 500


@app.route('/schema', methods=['GET'])
def schema():
    """Get available scheme information"""

    try:

        scheme_names = sorted(set(
            doc['scheme_name']
            for doc in rag_system.searcher.documents
        ))

        schemes_info = {
            'total_chunks': len(
                rag_system.searcher.documents
            ),
            'total_schemes': len(scheme_names),
            'schemes': scheme_names
        }

        return jsonify(
            schemes_info
        ), 200

    except Exception as e:

        logger.error(
            f"Error retrieving schema: {e}"
        )

        return jsonify({
            'error': 'Internal server error'
        }), 500


@app.route('/test', methods=['GET'])
def test():
    """Test endpoint"""

    test_question = (
        "What are the education schemes available?"
    )

    result = rag_system.generate_answer(
        test_question
    )

    return jsonify({
        'test_question': test_question,
        'answer': result['answer_text'],
        'sources': result['sources'],
        'chunks_available': len(
            rag_system.searcher.documents
        )
    }), 200


if __name__ == '__main__':

    logger.info(
        "Starting RAG Pipeline API on port 8000..."
    )

    app.run(
        debug=True,
        host='0.0.0.0',
        port=8000
    )