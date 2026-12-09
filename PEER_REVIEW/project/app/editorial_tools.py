import json
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

REQUIRED_FIELDS = ('title', 'genre', 'target_audience', 'word_count', 'synopsis', 'writing_sample')

def load_json(path):
    with Path(path).open(encoding='utf-8') as f:
        return json.load(f)

def missing_fields(proposal):
    return [field for field in REQUIRED_FIELDS
            if proposal.get(field) is None or
            (isinstance(proposal.get(field), str) and not proposal[field].strip())]

class EditorialTools:
    def __init__(self, data_dir='data'):
        self.data_dir = Path(data_dir)

    def get_proposal(self, proposal_id):
        data = load_json(self.data_dir / 'book_proposals.json')
        proposal = next((p for p in data['proposals'] if p['id'] == proposal_id), None)
        if proposal is None:
            return {'status': 'not_found', 'proposal_id': proposal_id}
        return {'status': 'ok', 'proposal': proposal, 'missing_fields': missing_fields(proposal)}

    def get_publisher_criteria(self):
        return {'status': 'ok', 'criteria': load_json(self.data_dir / 'publisher_criteria.json')}

    def check_publisher_alignment(self, proposal_id):
        result = self.get_proposal(proposal_id)
        if result['status'] != 'ok':
            return result
        p = result['proposal']
        profile = self.get_publisher_criteria()['criteria']['publisher_profile']
        def match(field, accepted):
            value = p.get(field)
            if not isinstance(value, str) or not value.strip():
                return None
            return value.strip().casefold() in [v.casefold() for v in accepted]
        count = p.get('word_count')
        limits = profile['word_count']
        return {
            'status': 'ok',
            'genre_match': match('genre', profile['accepted_genres']),
            'audience_match': match('target_audience', profile['target_audiences']),
            'word_count_match': limits['min'] <= count <= limits['max'] if type(count) is int and count > 0 else None,
            'reported_word_count': count,
            'word_count_limits': limits,
            'missing_fields': result['missing_fields'],
            'note': 'Checks declared metadata only; null means not assessable. Interpret synopsis alignment separately.'
        }

    def find_comparable_books(self, proposal_id, top_k=5, query=None):
        result = self.get_proposal(proposal_id)
        if result['status'] != 'ok':
            return result
        p = result['proposal']
        synopsis, genre = p.get('synopsis'), p.get('genre')
        if not isinstance(synopsis, str) or not synopsis.strip() or not isinstance(genre, str) or not genre.strip():
            return {'status': 'not_assessable', 'reason': 'A genre and synopsis are required.'}
        if type(top_k) is not int or not 1 <= top_k <= 10:
            return {'status': 'invalid_arguments', 'reason': 'top_k must be an integer from 1 to 10.'}
        if query is not None and (not isinstance(query, str) or not query.strip() or len(query) > 1000):
            return {'status': 'invalid_arguments', 'reason': 'query must be nonempty text of at most 1000 characters.'}
        catalogue = load_json(self.data_dir / 'market_catalogue.json')['books']
        candidates = [b for b in catalogue if genre.casefold() in [g.casefold() for g in b.get('genres', [])] and isinstance(b.get('description'), str) and b['description'].strip()]
        if not candidates:
            return {'status': 'no_candidates', 'reason': 'No matching genre records in the catalogue.'}
        text = query or synopsis
        vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
        matrix = vectorizer.fit_transform([b['description'] for b in candidates])
        scores = cosine_similarity(vectorizer.transform([text]), matrix)[0]
        order = sorted(range(len(candidates)), key=lambda i: (-scores[i], candidates[i]['id']))
        books = []
        for i in order[:top_k]:
            if scores[i] <= 0:
                continue
            b = candidates[i]
            books.append({k: b.get(k) for k in ('id', 'title', 'genres', 'publication_year', 'description', 'source_url')} | {'similarity': round(float(scores[i]), 4)})
        return {'status': 'ok' if books else 'no_matches', 'query': text, 'candidate_count': len(candidates), 'books': books, 'note': 'Lexical similarity only, not originality, plagiarism, demand or sales evidence.'}

def tool_spec(name, description, properties=None, required=None):
    return {'type': 'function', 'function': {'name': name, 'description': description,
            'parameters': {'type': 'object', 'properties': properties or {}, 'required': required or [], 'additionalProperties': False}}}

ID = {'type': 'string', 'description': 'The requested proposal ID.'}
TOOLS = [
    tool_spec('get_proposal', 'Read a submission and identify missing fields.', {'proposal_id': ID}, ['proposal_id']),
    tool_spec('get_publisher_criteria', 'Read the publisher profile and evaluation criteria.'),
    tool_spec('check_publisher_alignment', 'Check declared genre, audience and word count against the publisher requirements.', {'proposal_id': ID}, ['proposal_id']),
    tool_spec('find_comparable_books', 'Search catalogue descriptions within the proposal genre. Default query is synopsis; optionally refine with a concise thematic query.', {'proposal_id': ID, 'top_k': {'type':'integer', 'minimum':1, 'maximum':10}, 'query': {'type':'string'}}, ['proposal_id'])
]
