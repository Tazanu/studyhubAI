"""
Content-Based Recommender System
Uses TF-IDF and cosine similarity to recommend content based on user preferences.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from db.connection import query_df


# Action weights - partial match keys
ACTION_WEIGHTS = {
    'download': 3,
    'download_note': 3,
    'book': 3,
    'book_tutor': 3,
    'join': 2,
    'join_group': 2,
    'view': 1,
    'view_note': 1,
    'view_tutor': 1,
    'view_question': 1
}


def _get_user_profile_tags(user_id: int) -> dict:
    """
    Get weighted tags from user's activity history.
    Returns dict of {content_id: tag_string}
    """
    # Query user's activity with content tags
    sql = """
        SELECT ua.content_id, ct.tag, 
               COALESCE(ua.action_type, 'view') as action_type
        FROM user_activity ua
        JOIN content_tags ct ON ua.content_id = ct.content_id 
            AND ua.content_type = ct.content_type
        WHERE ua.user_id = %s
    """
    df = query_df(sql, (user_id,))
    
    print(f"[DEBUG] User profile query returned {len(df)} rows for user {user_id}")
    print(f"[DEBUG] DataFrame columns: {df.columns.tolist()}")
    if not df.empty:
        print(f"[DEBUG] First few rows: {df.head()}")
    
    if df.empty:
        return {}
    
    # Build weighted profile: group tags by content_id
    user_content_tags = {}
    for _, row in df.iterrows():
        content_id = row['content_id']
        tag = row['tag']
        action = row['action_type'].lower() if row['action_type'] else 'view'
        weight = ACTION_WEIGHTS.get(action, 1)
        
        if content_id not in user_content_tags:
            user_content_tags[content_id] = []
        # Add tag multiple times based on weight
        user_content_tags[content_id].extend([tag] * weight)
    
    return user_content_tags


def _get_all_content_tags(content_type: str) -> dict:
    """
    Get all tags for available content of given type.
    Returns dict of {content_id: tag_string}
    """
    sql = """
        SELECT content_id, GROUP_CONCAT(tag SEPARATOR ' ') as tags
        FROM content_tags
        WHERE content_type = %s
        GROUP BY content_id
    """
    df = query_df(sql, (content_type,))
    
    if df.empty:
        return {}
    
    return dict(zip(df['content_id'], df['tags']))


def _get_seen_content_ids(user_id: int, content_type: str) -> set:
    """
    Get content IDs that user has already interacted with.
    """
    sql = """
        SELECT DISTINCT content_id
        FROM user_activity
        WHERE user_id = %s AND content_type = %s
    """
    df = query_df(sql, (user_id, content_type))
    
    if df.empty:
        return set()
    
    return set(df['content_id'].tolist())


def recommend_by_content(user_id: int, content_type: str) -> list:
    """
    Recommend content based on user's content tag preferences.
    
    Args:
        user_id: The user ID to get recommendations for
        content_type: Type of content to recommend (e.g., 'note', 'tutor', 'group')
    
    Returns:
        List of dicts: [{"content_id": 1, "score": 0.87, "algorithm": "content_based"}]
    """
    print(f"[DEBUG] recommend_by_content called for user {user_id}, type {content_type}")
    
    # Get user's profile tags from their activity
    user_content_tags = _get_user_profile_tags(user_id)
    
    print(f"[DEBUG] user_content_tags: {user_content_tags}")
    
    if not user_content_tags:
        print("[DEBUG] No user content tags, returning empty")
        return []
    
    # Build user profile string (weighted by activity)
    user_profile_tags = []
    for tags in user_content_tags.values():
        user_profile_tags.extend(tags)
    user_profile_string = ' '.join(user_profile_tags)
    
    print(f"[DEBUG] user_profile_string: {user_profile_string}")
    
    if not user_profile_string.strip():
        print("[DEBUG] Empty profile string, returning empty")
        return []
    
    # Get all available content tags for this content type
    all_content_tags = _get_all_content_tags(content_type)
    print(f"[DEBUG] all_content_tags: {all_content_tags}")
    
    if not all_content_tags:
        return []
    
    # Get content user has already seen
    seen_content_ids = _get_seen_content_ids(user_id, content_type)
    
    # Build corpus for TF-IDF (user profile + all content)
    content_ids = []
    documents = []
    
    # Add user profile as first document
    documents.append(user_profile_string)
    
    # Add all content documents
    for content_id, tags in all_content_tags.items():
        if content_id not in seen_content_ids:  # Exclude already seen
            content_ids.append(content_id)
            documents.append(tags)
    
    if len(documents) <= 1:
        return []
    
    # Create TF-IDF vectors
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(documents)
    
    # Calculate cosine similarity between user profile and all content
    user_vector = tfidf_matrix[0:1]
    content_vectors = tfidf_matrix[1:]
    
    similarities = cosine_similarity(user_vector, content_vectors).flatten()
    
    # Build results with score threshold
    MIN_SCORE_THRESHOLD = 0.05
    MAX_RESULTS = 10
    
    results = []
    for i, score in enumerate(similarities):
        if score >= MIN_SCORE_THRESHOLD:
            results.append({
                "content_id": int(content_ids[i]),
                "score": round(float(score), 2),
                "algorithm": "content_based"
            })
    
    # Sort by score descending and return top 10
    results.sort(key=lambda x: x['score'], reverse=True)
    return results[:MAX_RESULTS]
