# vector_search.py
import sqlite3, os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DB_PATH = os.environ.get("DB_PATH", "maintenance.db")

def load_corpus():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT solution_id, issue_category, problem_description, solution_steps FROM solutions_database")
    rows = cur.fetchall()
    conn.close()
    docs, ids = [], []
    for sid, cat, desc, steps in rows:
        text = f"Category: {cat}. Problem: {desc}. Solution: {steps}"
        ids.append(sid)
        docs.append(text)
    return ids, docs

def search_solutions(query_text: str, top_k: int = 3):
    ids, docs = load_corpus()
    if not docs:
        return []
    vect = TfidfVectorizer()
    X = vect.fit_transform(docs + [query_text])
    sims = cosine_similarity(X[-1], X[:-1]).flatten()
    ranked = sorted(zip(ids, sims), key=lambda x: x[1], reverse=True)[:top_k]
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    results = []
    for sid, score in ranked:
        cur.execute("SELECT issue_category, problem_description, solution_steps, estimated_cost, estimated_time, difficulty_level FROM solutions_database WHERE solution_id=?", (sid,))
        row = cur.fetchone()
        if row:
            results.append({
                "solution_id": sid,
                "similarity": float(score),
                "issue_category": row[0],
                "problem_description": row[1],
                "solution_steps": row[2],
                "estimated_cost": row[3],
                "estimated_time": row[4],
                "difficulty_level": row[5],
            })
    conn.close()
    return results
