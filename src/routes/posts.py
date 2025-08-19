from flask import Blueprint, jsonify, request
from src.models.post import Post, db
from datetime import datetime

posts_bp = Blueprint('posts', __name__)

@posts_bp.route('/posts', methods=['GET'])
def get_posts():
    """Get all posts with optional pagination and search"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        search = request.args.get('search', '', type=str)
        category = request.args.get('category', '', type=str)
        
        query = Post.query
        
        # Apply search filter
        if search:
            query = query.filter(
                Post.title.contains(search) | 
                Post.content.contains(search) |
                Post.tags.contains(search)
            )
        
        # Apply category filter
        if category:
            query = query.filter(Post.category == category)
        
        # Order by published date (newest first)
        query = query.order_by(Post.published_at.desc())
        
        # Paginate
        posts = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        return jsonify({
            'posts': [post.to_dict() for post in posts.items],
            'total': posts.total,
            'pages': posts.pages,
            'current_page': page,
            'per_page': per_page,
            'has_next': posts.has_next,
            'has_prev': posts.has_prev
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@posts_bp.route('/posts/<int:post_id>', methods=['GET'])
def get_post(post_id):
    """Get a single post by ID"""
    try:
        post = Post.query.get_or_404(post_id)
        
        # Increment view count
        post.views += 1
        db.session.commit()
        
        return jsonify(post.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@posts_bp.route('/posts', methods=['POST'])
def create_post():
    """Create a new post"""
    try:
        data = request.get_json()
        
        if not data or not data.get('title') or not data.get('content'):
            return jsonify({'error': 'Title and content are required'}), 400
        
        post = Post(
            title=data['title'],
            excerpt=data.get('excerpt', ''),
            content=data['content'],
            image_url=data.get('image_url'),
            author=data.get('author', 'Anime News Bot'),
            category=data.get('category', 'News'),
            source_url=data.get('source_url')
        )
        
        # Set tags if provided
        if data.get('tags'):
            post.set_tags(data['tags'])
        
        db.session.add(post)
        db.session.commit()
        
        return jsonify(post.to_dict()), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@posts_bp.route('/posts/<int:post_id>/like', methods=['POST'])
def like_post(post_id):
    """Like a post"""
    try:
        post = Post.query.get_or_404(post_id)
        post.likes += 1
        db.session.commit()
        
        return jsonify({'likes': post.likes})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@posts_bp.route('/categories', methods=['GET'])
def get_categories():
    """Get all unique categories"""
    try:
        categories = db.session.query(Post.category).distinct().all()
        return jsonify([cat[0] for cat in categories if cat[0]])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@posts_bp.route('/stats', methods=['GET'])
def get_stats():
    """Get blog statistics"""
    try:
        total_posts = Post.query.count()
        total_views = db.session.query(db.func.sum(Post.views)).scalar() or 0
        total_likes = db.session.query(db.func.sum(Post.likes)).scalar() or 0
        
        return jsonify({
            'total_posts': total_posts,
            'total_views': total_views,
            'total_likes': total_likes
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

