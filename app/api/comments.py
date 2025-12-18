from flask import jsonify, request
from app import db
from app.models import Comment, Task
from . import bp
from .errors import bad_request, not_found

@bp.route('/tasks/<int:task_id>/comments', methods=['POST'])
def create_comment(task_id):
    task = Task.query.get_or_404(task_id)
    data = request.get_json() or {}
    if 'content' not in data or not data['content'].strip():
        return bad_request('Comment content is required')
    
    comment = Comment(content=data['content'], task_id=task_id)
    db.session.add(comment)
    db.session.commit()
    return jsonify(comment.to_dict()), 201

@bp.route('/tasks/<int:task_id>/comments/<int:comment_id>', methods=['PUT'])
def update_comment(task_id, comment_id):
    comment = Comment.query.filter_by(id=comment_id, task_id=task_id).first()
    if not comment:
        return not_found('Comment not found')
    
    data = request.get_json() or {}
    if 'content' not in data or not data['content'].strip():
        return bad_request('Comment content is required')
    
    comment.content = data['content']
    db.session.commit()
    return jsonify(comment.to_dict())

@bp.route('/tasks/<int:task_id>/comments/<int:comment_id>', methods=['DELETE'])
def delete_comment(task_id, comment_id):
    comment = Comment.query.filter_by(id=comment_id, task_id=task_id).first()
    if not comment:
        return not_found('Comment not found')
    
    db.session.delete(comment)
    db.session.commit()
    return '', 204

@bp.route('/tasks/<int:task_id>/comments', methods=['GET'])
def get_comments(task_id):
    task = Task.query.get_or_404(task_id)
    return jsonify({
        'task_id': task_id,
        'comments': [comment.to_dict() for comment in task.comments]
    })

@bp.route('/tasks/<int:task_id>/comments/<int:comment_id>', methods=['GET'])
def get_comment(task_id, comment_id):
    comment = Comment.query.filter_by(id=comment_id, task_id=task_id).first()
    if not comment:
        return not_found('Comment not found')
    return jsonify(comment.to_dict())
