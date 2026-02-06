from flask import Flask, render_template, request, jsonify, session
import sqlite3
from datetime import datetime
import json
from reviewer_engine import CodeReviewEngine

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'

# Initialize code review engine
reviewer = CodeReviewEngine()

# Initialize database
def init_db():
    """Initialize SQLite database for storing review history"""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    # Create reviews table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            language TEXT,
            code_snippet TEXT,
            issues_found INTEGER,
            review_result TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create statistics table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS statistics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            total_reviews INTEGER DEFAULT 0,
            total_issues INTEGER DEFAULT 0,
            total_lines INTEGER DEFAULT 0,
            last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

# Call init_db on startup
init_db()

# Routes
@app.route('/')
def index():
    """Main code review interface"""
    if 'session_id' not in session:
        session['session_id'] = datetime.now().strftime('%Y%m%d%H%M%S')
    return render_template('index.html')

@app.route('/about')
def about():
    """About page"""
    return render_template('about.html')

@app.route('/api/review', methods=['POST'])
def review_code():
    """
    API endpoint to review code
    Receives: { code: string, language: string }
    Returns: { success: bool, data: object }
    """
    try:
        data = request.get_json()
        code = data.get('code', '')
        language = data.get('language', 'javascript')
        
        if not code:
            return jsonify({
                'success': False,
                'error': 'No code provided'
            }), 400
        
        # Get review from AI engine
        review_result = reviewer.review_code(code, language)
        
        # Store in database
        store_review(code, language, review_result)
        
        # Update statistics
        update_statistics(code, review_result)
        
        return jsonify({
            'success': True,
            'data': review_result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    """Get review history for current session"""
    try:
        session_id = session.get('session_id', '')
        
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, language, code_snippet, issues_found, timestamp
            FROM reviews
            WHERE session_id = ?
            ORDER BY timestamp DESC
            LIMIT 10
        ''', (session_id,))
        
        reviews = []
        for row in cursor.fetchall():
            reviews.append({
                'id': row[0],
                'language': row[1],
                'code_snippet': row[2][:100] + '...' if len(row[2]) > 100 else row[2],
                'issues_found': row[3],
                'timestamp': row[4]
            })
        
        conn.close()
        
        return jsonify({
            'success': True,
            'data': reviews
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get overall statistics"""
    try:
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT total_reviews, total_issues, total_lines
            FROM statistics
            ORDER BY id DESC
            LIMIT 1
        ''')
        
        row = cursor.fetchone()
        
        if row:
            stats = {
                'totalReviews': row[0],
                'totalIssues': row[1],
                'totalLines': row[2]
            }
        else:
            stats = {
                'totalReviews': 0,
                'totalIssues': 0,
                'totalLines': 0
            }
        
        conn.close()
        
        return jsonify({
            'success': True,
            'data': stats
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/languages', methods=['GET'])
def get_languages():
    """Get supported programming languages"""
    languages = [
        {'value': 'python', 'label': 'Python'},
        {'value': 'javascript', 'label': 'JavaScript'},
        {'value': 'java', 'label': 'Java'},
        {'value': 'cpp', 'label': 'C++'},
        {'value': 'c', 'label': 'C'},
        {'value': 'csharp', 'label': 'C#'},
        {'value': 'go', 'label': 'Go'},
        {'value': 'rust', 'label': 'Rust'},
        {'value': 'php', 'label': 'PHP'},
        {'value': 'ruby', 'label': 'Ruby'},
        {'value': 'swift', 'label': 'Swift'},
        {'value': 'kotlin', 'label': 'Kotlin'},
        {'value': 'typescript', 'label': 'TypeScript'},
        {'value': 'react', 'label': 'React/JSX'},
        {'value': 'html', 'label': 'HTML'},
        {'value': 'css', 'label': 'CSS'},
    ]
    return jsonify(languages)

# Helper functions
def store_review(code, language, review_result):
    """Store review in database"""
    try:
        session_id = session.get('session_id', '')
        issues_count = len(review_result.get('issues', []))
        
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO reviews (session_id, language, code_snippet, issues_found, review_result)
            VALUES (?, ?, ?, ?, ?)
        ''', (session_id, language, code, issues_count, json.dumps(review_result)))
        
        conn.commit()
        conn.close()
        
    except Exception as e:
        print(f"Error storing review: {e}")

def update_statistics(code, review_result):
    """Update global statistics"""
    try:
        lines_count = len(code.split('\n'))
        issues_count = len(review_result.get('issues', []))
        
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        
        # Check if statistics exist
        cursor.execute('SELECT id, total_reviews, total_issues, total_lines FROM statistics ORDER BY id DESC LIMIT 1')
        row = cursor.fetchone()
        
        if row:
            # Update existing
            cursor.execute('''
                UPDATE statistics
                SET total_reviews = ?,
                    total_issues = ?,
                    total_lines = ?,
                    last_updated = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (row[1] + 1, row[2] + issues_count, row[3] + lines_count, row[0]))
        else:
            # Insert new
            cursor.execute('''
                INSERT INTO statistics (total_reviews, total_issues, total_lines)
                VALUES (?, ?, ?)
            ''', (1, issues_count, lines_count))
        
        conn.commit()
        conn.close()
        
    except Exception as e:
        print(f"Error updating statistics: {e}")

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)