import pandas as pd
import os
import requests
import zipfile
import io
from sklearn.metrics.pairwise import cosine_similarity

DATA_DIR = "data"
MOVIES_CSV = os.path.join(DATA_DIR, "movies.csv")
RATINGS_CSV = os.path.join(DATA_DIR, "ratings.csv")

def safe_remove(file):
    if os.path.exists(file):
        os.remove(file)

def download_dataset():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

    # If file exists but is empty or broken, delete it
    for f in [MOVIES_CSV, RATINGS_CSV]:
        if os.path.exists(f) and os.path.getsize(f) == 0:
            safe_remove(f)

    if not os.path.exists(MOVIES_CSV) or not os.path.exists(RATINGS_CSV):
        print("Downloading MovieLens dataset (safe mode)...")

        url = "https://files.grouplens.org/datasets/movielens/ml-latest-small.zip"
        r = requests.get(url, timeout=30)

        zip_file = zipfile.ZipFile(io.BytesIO(r.content))
        zip_file.extractall(DATA_DIR)

        movies = pd.read_csv(f"{DATA_DIR}/ml-latest-small/movies.csv")
        ratings = pd.read_csv(f"{DATA_DIR}/ml-latest-small/ratings.csv")

        movies.to_csv(MOVIES_CSV, index=False)
        ratings.to_csv(RATINGS_CSV, index=False)

download_dataset()

# ✅ FINAL SAFE LOAD
movies = pd.read_csv(MOVIES_CSV)
ratings = pd.read_csv(RATINGS_CSV)

pivot = ratings.pivot_table(
    index="userId",
    columns="movieId",
    values="rating"
).fillna(0)

similarity = cosine_similarity(pivot.T)

def recommend_movies(movie_id, n=5):
    if movie_id not in pivot.columns:
        return movies.head(n)

    idx = list(pivot.columns).index(movie_id)
    scores = list(enumerate(similarity[idx]))
    scores = sorted(scores, key=lambda x: x[1], reverse=True)

    movie_ids = [pivot.columns[i[0]] for i in scores[1:n+1]]
    return movies[movies["movieId"].isin(movie_ids)]
