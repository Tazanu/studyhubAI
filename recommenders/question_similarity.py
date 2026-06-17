"""
Question Similarity Module
Finds similar questions using TF-IDF and cosine similarity.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from db.connection import query_df


MAX_RESULTS = 5
MAX_QUESTIONS = 1000
DEFAULT_THRESHOLD = 0.35


def _get_all_questions() -> list:
    """Get all questions from the database."""
    sql = """
        SELECT id, title, content, subject
        FROM questions
        LIMIT %s
    """
    df = query_df(sql, (MAX_QUESTIONS,))
    
    if df.empty:
        return []
    
    # Combine title and content into one text field
    questions = []
    for _, row in df.iterrows():
        questions.append({
            'question_id': row['id'],
            'title': row['title'] or '',
            'body': row['content'] or '',
            'subject': row['subject'] or '',
            'text': f"{row['title'] or ''} {row['content'] or ''}"
        })
    
    return questions


def find_similar_questions(new_question: str, threshold: float = DEFAULT_THRESHOLD) -> list:
    """
    Find similar questions from the database based on a new question.
    
    Args:
        new_question: The question text to find similarities for
        threshold: Minimum similarity score (default 0.35)
    
    Returns:
        List of dicts: [{"question_id": 1, "title": "...", 
                        "subject": "...", "similarity": 0.71}]
    """
    # Get all approved questions
    questions = _get_all_questions()
    
    if not questions:
        return []
    
    # Build corpus: new_question + all existing questions
    documents = [new_question]
    for q in questions:
        documents.append(q['text'])
    
    # Create TF-IDF vectors with specified parameters
    vectorizer = TfidfVectorizer(
        stop_words='english',
        ngram_range=(1, 2)
    )
    
    tfidf_matrix = vectorizer.fit_transform(documents)
    
    # Compute cosine similarity between new question and all existing questions
    new_question_vector = tfidf_matrix[0:1]
    existing_vectors = tfidf_matrix[1:]
    
    similarities = cosine_similarity(new_question_vector, existing_vectors).flatten()
    
    # Build results with threshold filter
    results = []
    for i, similarity in enumerate(similarities):
        if similarity >= threshold:
            results.append({
                "question_id": int(questions[i]['question_id']),
                "title": questions[i]['title'],
                "subject": questions[i]['subject'],
                "similarity": round(float(similarity), 2)
            })
    
    # Sort by similarity descending and return top 5
    results.sort(key=lambda x: x['similarity'], reverse=True)
    return results[:MAX_RESULTS]
