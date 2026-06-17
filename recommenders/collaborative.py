"""
Collaborative Filtering Recommender System
Uses user-item interaction matrix and cosine similarity.
"""

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from db.connection import query_df


MIN_SIMILARITY_THRESHOLD = 0.1
MIN_INTERACTIONS = 3
TOP_SIMILAR_USERS = 10
MAX_RESULTS = 10


def _get_interaction_matrix(content_type: str) -> tuple:
    """
    Build user-item interaction matrix from user_activity.
    
    Returns:
        tuple: (user_ids list, content_ids list, interaction_matrix)
    """
    sql = """
        SELECT user_id, content_id, COUNT(*) as interaction_count
        FROM user_activity
        WHERE content_type = %s
        GROUP BY user_id, content_id
    """
    df = query_df(sql, (content_type,))
    
    if df.empty:
        return [], [], np.array([])
    
    # Get unique users and content
    user_ids = sorted(df['user_id'].unique())
    content_ids = sorted(df['content_id'].unique())
    
    # Create mapping
    user_to_idx = {uid: idx for idx, uid in enumerate(user_ids)}
    content_to_idx = {cid: idx for idx, cid in enumerate(content_ids)}
    
    # Build interaction matrix
    matrix = np.zeros((len(user_ids), len(content_ids)))
    
    for _, row in df.iterrows():
        user_idx = user_to_idx[row['user_id']]
        content_idx = content_to_idx[row['content_id']]
        matrix[user_idx, content_idx] = row['interaction_count']
    
    return user_ids, content_ids, matrix


def _get_seen_content_ids(user_id: int, content_type: str) -> set:
    """Get content IDs that user has already interacted with."""
    sql = """
        SELECT DISTINCT content_id
        FROM user_activity
        WHERE user_id = %s AND content_type = %s
    """
    df = query_df(sql, (user_id, content_type))
    
    if df.empty:
        return set()
    
    return set(df['content_id'].tolist())


def recommend_collaborative(user_id: int, content_type: str) -> list:
    """
    Recommend content using collaborative filtering.
    
    Args:
        user_id: The user ID to get recommendations for
        content_type: Type of content to recommend
    
    Returns:
        List of dicts: [{"content_id": 1, "score": 0.74, "algorithm": "collaborative"}]
    """
    # Build interaction matrix
    user_ids, content_ids, matrix = _get_interaction_matrix(content_type)
    
    if matrix.size == 0:
        return []
    
    # Check if user exists in matrix
    if user_id not in user_ids:
        return []
    
    user_idx = user_ids.index(user_id)
    user_interactions = matrix[user_idx].sum()
    
    # Check minimum interactions requirement
    if user_interactions < MIN_INTERACTIONS:
        return []
    
    # Calculate cosine similarity between target user and all other users
    user_vector = matrix[user_idx:user_idx+1]
    all_user_vectors = matrix
    
    similarities = cosine_similarity(user_vector, all_user_vectors).flatten()
    
    # Set own similarity to -1 to exclude
    similarities[user_idx] = -1
    
    # Find top 10 most similar users above threshold
    similar_users = []
    for idx, sim in enumerate(similarities):
        if sim >= MIN_SIMILARITY_THRESHOLD:
            similar_users.append((idx, sim))
    
    similar_users.sort(key=lambda x: x[1], reverse=True)
    similar_users = similar_users[:TOP_SIMILAR_USERS]
    
    if not similar_users:
        return []
    
    # Get content user has already seen
    seen_content_ids = _get_seen_content_ids(user_id, content_type)
    
    # Score content based on similar users' interactions
    content_scores = {}
    
    for similar_idx, similarity in similar_users:
        for content_idx, interaction_count in enumerate(matrix[similar_idx]):
            if interaction_count > 0:
                content_id = content_ids[content_idx]
                
                # Skip already seen content
                if content_id in seen_content_ids:
                    continue
                
                if content_id not in content_scores:
                    content_scores[content_id] = 0.0
                
                # Weighted sum: similarity * interaction count
                content_scores[content_id] += similarity * interaction_count
    
    # Build results list
    results = []
    for content_id, score in content_scores.items():
        # Normalize scores to 0-1 range
        max_score = max(content_scores.values()) if content_scores else 1
        normalized_score = score / max_score if max_score > 0 else 0
        
        results.append({
            "content_id": int(content_id),
            "score": round(float(normalized_score), 2),
            "algorithm": "collaborative"
        })
    
    # Sort by score descending and return top 10
    results.sort(key=lambda x: x['score'], reverse=True)
    return results[:MAX_RESULTS]
