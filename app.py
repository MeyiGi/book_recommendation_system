from flask import Flask, jsonify, render_template, request, send_from_directory
from pathlib import Path
import pandas as pd
from recommender import recommend_for_user

app = Flask(__name__, static_folder='static', template_folder='templates')

DATA_DIR = Path(__file__).resolve().parent / 'data'
print(DATA_DIR)
# print("📂 Loading from:", DATA_DIR)

books = pd.read_csv(DATA_DIR / 'books.csv').to_dict(orient='records')
users = pd.read_csv(DATA_DIR / 'users.csv').to_dict(orient='records')
interactions = pd.read_csv(DATA_DIR / 'interactions.csv').to_dict(orient='records')

@app.route('/')
def index():
    return render_template('viz.html')

@app.route('/api/books')
def api_books():
    # return only selected fields to reduce payload
    # MODIFICATION: Add author, year, and language to the payload
    return jsonify([{
        'book_id': int(b['book_id']),
        'display_title': b['display_title'],
        'popularity_score': float(b['popularity_score']),
        'genre': b.get('genre', ''),
        'author': b.get('author', 'Unknown'),
        'year': b.get('year', ''),
        'language': b.get('language', '')
    } for b in books])

@app.route('/api/users')
def api_users():
    # MODIFICATION: Add country to the payload
    return jsonify([{
        'user_id': int(u['user_id']),
        'name': u['name'],
        'preferred_genres': u.get('preferred_genres',''),
        'country': u.get('country', '')
    } for u in users])

@app.route('/api/links')
def api_links():
    # return interactions as links: source 'u{user_id}' -> target 'b{book_id}'
    links = []
    for it in interactions:
        links.append({'source': f"u{int(it['user_id'])}", 'target': f"b{int(it['book_id'])}", 'rating': int(it.get('rating',0))})
    return jsonify(links)

@app.route('/api/recommend/<int:user_id>')
def api_recommend(user_id):
    method = request.args.get('method','hybrid')
    recs = recommend_for_user(user_id, N=12, method=method)
    return jsonify(recs)

# Static files fallback (not necessary but convenient)
@app.route('/static/<path:filename>')
def static_files(filename):
    return send_from_directory(Path(__file__).resolve().parent / 'static', filename)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
