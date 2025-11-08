import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
books = pd.read_csv(DATA_DIR / 'books.csv')
users = pd.read_csv(DATA_DIR / 'users.csv')
interactions = pd.read_csv(DATA_DIR / 'interactions.csv')

books_sorted = books.sort_values('popularity_score', ascending=False)
global_rank = books_sorted['book_id'].astype(int).tolist()

def recommend_for_user(user_id, N=10, method='hybrid'):
    user_id = int(user_id)
    seen = set(interactions[interactions['user_id']==user_id]['book_id'].astype(int).tolist())
    if method == 'popularity':
        recs = [int(b) for b in global_rank if int(b) not in seen]
        return recs[:N]
    if method == 'genre':
        pref = users.loc[users['user_id']==user_id, 'preferred_genres'].iloc[0]
        pref_genres = [g.strip() for g in str(pref).split(';') if g.strip()]
        candidates = books[books['genre'].isin(pref_genres)].sort_values('popularity_score', ascending=False)
        recs = [int(b) for b in candidates['book_id'].tolist() if int(b) not in seen]
        for b in global_rank:
            if len(recs) >= N:
                break
            if b not in seen and b not in recs:
                recs.append(int(b))
        return recs[:N]
    # hybrid
    pref = users.loc[users['user_id']==user_id, 'preferred_genres'].iloc[0]
    pref_genres = [g.strip() for g in str(pref).split(';') if g.strip()]
    candidates = books[books['genre'].isin(pref_genres)].sort_values('popularity_score', ascending=False)
    recs = [int(b) for b in candidates['book_id'].tolist() if int(b) not in seen]
    for b in global_rank:
        if len(recs) >= N:
            break
        if b not in seen and b not in recs:
            recs.append(int(b))
    return recs[:N]