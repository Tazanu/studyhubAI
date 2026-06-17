"""
Hybrid Recommender System
Combines content-based and collaborative filtering recommendations.
"""

from db.connection import query_df
from recommenders.content_based import recommend_by_content
from recommenders.collaborative import recommend_collaborative


MAX_RESULTS = 10


def _get_user_activity_count(user_id: int) -> int:
    """Get total number of interactions for a user."""
    sql = """
        SELECT COUNT(*) as count
        FROM user_activity
        WHERE user_id = %s
    """
    df = query_df(sql, (user_id,))
    
    if df.empty:
        return 0
    
    return int(df['count'].iloc[0])


def _get_blending_weights(activity_count: int) -> tuple:
    """
    Determine alpha (content-based) and beta (collaborative) weights.
    
    Returns:
        tuple: (alpha, beta)
    """
    if activity_count < 10:
        return 0.9, 0.1
    elif activity_count <= 50:
        return 0.6, 0.4
    else:
        return 0.4, 0.6


def hybrid_recommend(user_id: int, content_type: str) -> list:
    """
    Recommend content using hybrid approach (content-based + collaborative).
    
    Args:
        user_id: The user ID to get recommendations for
        content_type: Type of content to recommend
    
    Returns:
        List of dicts: [{"content_id": 1, "score": 0.74, "algorithm": "hybrid"}]
    """
    # Get user's activity count
    activity_count = _get_user_activity_count(user_id)
    
    # Determine blending weights
    alpha, beta = _get_blending_weights(activity_count)
    
    # Get recommendations from both algorithms
    content_results = recommend_by_content(user_id, content_type)
    collab_results = recommend_collaborative(user_id, content_type)
    
    # Create score lookup dictionaries
    content_scores = {r['content_id']: r['score'] for r in content_results}
    collab_scores = {r['content_id']: r['score'] for r in collab_results}
    
    # Get all unique content IDs from both algorithms
    all_content_ids = set(content_scores.keys()) | set(collab_scores.keys())
    
    # Calculate hybrid scores
    hybrid_scores = {}
    for content_id in all_content_ids:
        c_score = content_scores.get(content_id, 0)
        coll_score = collab_scores.get(content_id, 0)
        
        # Calculate final score using blending weights
        final_score = (alpha * c_score) + (beta * coll_score)
        
        if final_score > 0:
            hybrid_scores[content_id] = final_score
    
    # Build results list
    results = []
    for content_id, score in hybrid_scores.items():
        # Determine which algorithm contributed most
        c_score = content_scores.get(content_id, 0)
        coll_score = collab_scores.get(content_id, 0)
        
        if c_score >= coll_score:
            algorithm = "content_based"
        else:
            algorithm = "collaborative"
        
        results.append({
            "content_id": int(content_id),
            "score": round(float(score), 2),
            "algorithm": algorithm
        })
    
    # Sort by score descending and return top 10
    results.sort(key=lambda x: x['score'], reverse=True)
    return results[:MAX_RESULTS]
