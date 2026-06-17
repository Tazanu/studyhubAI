from flask import Flask, jsonify, request
from flask_cors import CORS
from config import get_config

# Import recommender modules
from recommenders.hybrid import hybrid_recommend
from recommenders.question_similarity import find_similar_questions

# Import db connection for content queries
from db.connection import query_df


def _get_note_details(content_ids: list) -> dict:
    """Fetch note details from database using IN clause."""
    if not content_ids:
        return {}
    
    # Convert to integers and get unique IDs
    content_ids = list(set(int(cid) for cid in content_ids))
    
    placeholders = ','.join(['%s'] * len(content_ids))
    sql = f"""
        SELECT id, title, subject
        FROM notes
        WHERE id IN ({placeholders})
    """
    df = query_df(sql, tuple(content_ids))
    
    if df.empty:
        return {}
    
    return {row['id']: {
        'id': int(row['id']),
        'title': row['title'],
        'subject': row['subject']
    } for _, row in df.iterrows()}


def _get_premium_note_details(content_ids: list) -> dict:
    """Fetch premium note details from database using IN clause."""
    if not content_ids:
        return {}
    
    content_ids = list(set(int(cid) for cid in content_ids))
    
    placeholders = ','.join(['%s'] * len(content_ids))
    sql = f"""
        SELECT id, title, subject
        FROM notes
        WHERE id IN ({placeholders})
    """
    df = query_df(sql, tuple(content_ids))
    
    if df.empty:
        return {}
    
    return {row['id']: {
        'id': int(row['id']),
        'title': row['title'],
        'subject': row['subject']
    } for _, row in df.iterrows()}


def _get_tutor_details(content_ids: list) -> dict:
    """Fetch tutor details from database using IN clause."""
    if not content_ids:
        return {}
    
    content_ids = list(set(int(cid) for cid in content_ids))
    
    placeholders = ','.join(['%s'] * len(content_ids))
    sql = f"""
        SELECT id, subjects, rating
        FROM tutors
        WHERE id IN ({placeholders})
    """
    df = query_df(sql, tuple(content_ids))
    
    if df.empty:
        return {}
    
    return {row['id']: {
        'id': int(row['id']),
        'subjects': row['subjects'],
        'rating': float(row['rating']) if row['rating'] else 0.0
    } for _, row in df.iterrows()}


def _get_group_details(content_ids: list) -> dict:
    """Fetch study group details from database using IN clause."""
    if not content_ids:
        return {}
    
    content_ids = list(set(int(cid) for cid in content_ids))
    
    placeholders = ','.join(['%s'] * len(content_ids))
    sql = f"""
        SELECT id, subject, current_members
        FROM study_groups
        WHERE id IN ({placeholders})
    """
    df = query_df(sql, tuple(content_ids))
    
    if df.empty:
        return {}
    
    return {row['id']: {
        'id': int(row['id']),
        'subject': row['subject'],
        'current_members': int(row['current_members'])
    } for _, row in df.iterrows()}


def _enrich_recommendations(recommendations: list, details_map: dict) -> list:
    """Merge recommendation scores with content details."""
    enriched = []
    for rec in recommendations:
        content_id = rec['content_id']
        if content_id in details_map:
            merged = {**rec, **details_map[content_id]}
            enriched.append(merged)
    return enriched


def create_app(config_name='development'):
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_object(get_config(config_name))
    
    # Configure CORS - Allow all origins in production (or specify your InfinityFree domain)
    CORS(app, resources={
        r"/*": {
            "origins": "*",  # Allow all origins - change to your domain in production
            "methods": ["GET", "POST", "OPTIONS"],
            "allow_headers": ["Content-Type"]
        }
    })
    
    # Health check endpoint
    @app.route('/health', methods=['GET'])
    def health():
        return jsonify({"status": "ok"})
    
    # Notes recommendations endpoint
    @app.route('/recommendations/notes', methods=['GET'])
    def recommend_notes():
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({"error": "user_id parameter is required"}), 400
        
        user_id = int(user_id)
        
        # Get hybrid recommendations for notes
        recommendations = hybrid_recommend(user_id, 'note')
        
        if not recommendations:
            return jsonify({"success": True, "user_id": user_id, "recommendations": [], "type": "notes"})
        
        # Fetch note details
        content_ids = [rec['content_id'] for rec in recommendations]
        note_details = _get_note_details(content_ids)
        
        # Enrich recommendations with content details
        enriched = _enrich_recommendations(recommendations, note_details)
        
        return jsonify({"success": True, "user_id": user_id, "recommendations": enriched, "type": "notes"})
    
    # Premium notes recommendations endpoint
    @app.route('/recommendations/premium_notes', methods=['GET'])
    def recommend_premium_notes():
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({"error": "user_id parameter is required"}), 400
        
        user_id = int(user_id)
        
        # Get hybrid recommendations for premium notes
        recommendations = hybrid_recommend(user_id, 'premium_note')
        
        if not recommendations:
            return jsonify({"success": True, "user_id": user_id, "recommendations": [], "type": "premium_notes"})
        
        # Fetch premium note details
        content_ids = [rec['content_id'] for rec in recommendations]
        note_details = _get_premium_note_details(content_ids)
        
        # Enrich recommendations with content details
        enriched = _enrich_recommendations(recommendations, note_details)
        
        return jsonify({"success": True, "user_id": user_id, "recommendations": enriched, "type": "premium_notes"})
    
    # Tutor recommendations endpoint
    @app.route('/recommendations/tutors', methods=['GET'])
    def recommend_tutors():
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({"error": "user_id parameter is required"}), 400
        
        user_id = int(user_id)
        
        # Get hybrid recommendations for tutors
        recommendations = hybrid_recommend(user_id, 'tutor')
        
        if not recommendations:
            return jsonify({"success": True, "user_id": user_id, "recommendations": [], "type": "tutors"})
        
        # Fetch tutor details
        content_ids = [rec['content_id'] for rec in recommendations]
        tutor_details = _get_tutor_details(content_ids)
        
        # Enrich recommendations with content details
        enriched = _enrich_recommendations(recommendations, tutor_details)
        
        return jsonify({"success": True, "user_id": user_id, "recommendations": enriched, "type": "tutors"})
    
    # Group recommendations endpoint
    @app.route('/recommendations/groups', methods=['GET'])
    def recommend_groups():
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({"error": "user_id parameter is required"}), 400
        
        user_id = int(user_id)
        
        # Get hybrid recommendations for groups
        recommendations = hybrid_recommend(user_id, 'group')
        
        if not recommendations:
            return jsonify({"success": True, "user_id": user_id, "recommendations": [], "type": "groups"})
        
        # Fetch group details
        content_ids = [rec['content_id'] for rec in recommendations]
        group_details = _get_group_details(content_ids)
        
        # Enrich recommendations with content details
        enriched = _enrich_recommendations(recommendations, group_details)
        
        return jsonify({"success": True, "user_id": user_id, "recommendations": enriched, "type": "groups"})
    
    # Similar questions endpoint
    @app.route('/recommendations/similar_questions', methods=['POST'])
    def similar_questions():
        data = request.get_json()
        if not data or 'question' not in data:
            return jsonify({"error": "question field is required in request body"}), 400
        
        question = data['question']
        similar = find_similar_questions(question)
        return jsonify({"question": question, "similar_questions": similar})
    
    return app

if __name__ == '__main__':
    app = create_app()
    config = get_config()
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
