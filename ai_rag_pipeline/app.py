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


class RAGSystem:
    """Wraps keyword-based chunk search and turns it into an answer."""

    def __init__(self):
        self.searcher = KeywordSearch()
        logger.info(
            f"Loaded {len(self.searcher.documents)} chunks "
            f"from {self.searcher.documents_path}"
        )

    def search_relevant_chunks(self, question, top_k=5):
        """Keyword-match the question against every chunk and return
        the best matches, each trimmed to only the relevant sentences."""

        return self.searcher.search(
            question,
            top_k=top_k,
            sentences_per_chunk=3
        )

    def generate_answer(self, question):
        """Build a clean, structured answer from the matched chunks."""

        results = self.search_relevant_chunks(question)

        if not results:
            return {
                "answer_text": (
                    "I couldn't find relevant information for your "
                    "query in the scheme documents."
                ),
                "sources": []
            }

        answer_lines = []

        for result in results:
            answer_lines.append(f"**{result['scheme_name']}**")

            for sentence in result["relevant_sentences"]:
                answer_lines.append(f"- {sentence}")

            answer_lines.append("")

        return {
            "answer_text": "\n".join(answer_lines).strip(),
            "sources": [
                {
                    "scheme_name": r["scheme_name"],
                    "file_name": r["file_name"],
                    "matched_keywords": r["matched_keywords"],
                    "score": r["score"]
                }
                for r in results
            ]
        }


# Initialize RAG system
rag_system = RAGSystem()


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""

    return jsonify({
        'status': 'healthy',
        'service': 'RAG Pipeline API',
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

        logger.info(
            f"Processing question: {question[:100]}"
        )

        result = rag_system.generate_answer(
            question
        )

        return jsonify({
            'question': question,
            'answer': result['answer_text'],
            'sources': result['sources'],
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