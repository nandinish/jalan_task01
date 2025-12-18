import os
import tempfile
import pytest
from datetime import datetime, timezone
from app import create_app, db
from app.models import Task, Comment

@pytest.fixture
def client():
    app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'SQLALCHEMY_TRACK_MODIFICATIONS': False
    })

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            # Add a test task
            task = Task(title='Test Task', description='Test Description')
            db.session.add(task)
            db.session.commit()
        yield client
        with app.app_context():
            db.drop_all()

def test_create_comment(client):
    # Test creating a new comment
    response = client.post('/api/tasks/1/comments', 
                         json={'content': 'Test comment'})
    assert response.status_code == 201
    data = response.get_json()
    assert 'id' in data
    assert data['content'] == 'Test comment'
    assert data['task_id'] == 1

def test_get_comments(client):
    # Add a comment first
    comment = Comment(content='Test comment', task_id=1)
    db.session.add(comment)
    db.session.commit()
    
    # Test getting all comments for a task
    response = client.get('/api/tasks/1/comments')
    assert response.status_code == 200
    data = response.get_json()
    assert 'comments' in data
    assert len(data['comments']) == 1
    assert data['comments'][0]['content'] == 'Test comment'

def test_get_comment(client):
    # Add a comment first
    comment = Comment(content='Test comment', task_id=1)
    db.session.add(comment)
    db.session.commit()
    
    # Test getting a specific comment
    response = client.get(f'/api/tasks/1/comments/{comment.id}')
    assert response.status_code == 200
    data = response.get_json()
    assert data['id'] == comment.id
    assert data['content'] == 'Test comment'

def test_update_comment(client):
    # Add a comment first
    comment = Comment(content='Old comment', task_id=1)
    db.session.add(comment)
    db.session.commit()
    
    # Test updating the comment
    response = client.put(f'/api/tasks/1/comments/{comment.id}',
                         json={'content': 'Updated comment'})
    assert response.status_code == 200
    data = response.get_json()
    assert data['content'] == 'Updated comment'
    
    # Verify the update in the database
    updated_comment = Comment.query.get(comment.id)
    assert updated_comment.content == 'Updated comment'

def test_delete_comment(client):
    # Add a comment first
    comment = Comment(content='Test comment', task_id=1)
    db.session.add(comment)
    db.session.commit()
    
    # Test deleting the comment
    response = client.delete(f'/api/tasks/1/comments/{comment.id}')
    assert response.status_code == 204
    
    # Verify the comment is deleted
    assert Comment.query.get(comment.id) is None

def test_comment_validation(client):
    # Test creating a comment with empty content
    response = client.post('/api/tasks/1/comments', json={'content': ''})
    assert response.status_code == 400
    
    # Test updating a comment with empty content
    comment = Comment(content='Test comment', task_id=1)
    db.session.add(comment)
    db.session.commit()
    
    response = client.put(f'/api/tasks/1/comments/{comment.id}',
                         json={'content': ''})
    assert response.status_code == 400

def test_nonexistent_resources(client):
    # Test getting a non-existent comment
    response = client.get('/api/tasks/1/comments/999')
    assert response.status_code == 404
    
    # Test updating a non-existent comment
    response = client.put('/api/tasks/1/comments/999',
                         json={'content': 'Test'})
    assert response.status_code == 404
    
    # Test deleting a non-existent comment
    response = client.delete('/api/tasks/1/comments/999')
    assert response.status_code == 404
    
    # Test getting comments for a non-existent task
    response = client.get('/api/tasks/999/comments')
    assert response.status_code == 404
