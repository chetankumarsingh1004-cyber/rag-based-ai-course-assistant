import os
import json
import time
import requests
import pandas as pd
import numpy as np
import joblib
from sklearn.metrics.pairwise import cosine_similarity


OLLAMA_URL = "http://localhost:11434/api/embed"
MODEL = "bge-m3"
BATCH_SIZE = 16          # try 8 if you get errors, 32 if you have a good GPU
JSON_DIR = "newjsons"

session = requests.Session()  # reuses the connection, slightly faster


def create_embedding(text_list, retries=3):
    for attempt in range(retries):
        try:
            r = session.post(
                OLLAMA_URL,
                json={
                    "model": MODEL,
                    "input": text_list,
                    "keep_alive": "30m",   # keeps the model loaded in memory
                },
                timeout=300,
            )
            data = r.json()
            if "embeddings" in data:
                return data["embeddings"]
            print(f"Ollama error (attempt {attempt + 1}): {data}")
        except Exception as e:
            print(f"Request failed (attempt {attempt + 1}): {e}")
        time.sleep(2)
    raise RuntimeError("Embedding failed after retries")


my_dicts = []
chunk_id = 0
start_time = time.time()

json_files = sorted(f for f in os.listdir(JSON_DIR) if f.endswith(".json"))

for file_no, json_file in enumerate(json_files, 1):
    with open(os.path.join(JSON_DIR, json_file), encoding="utf-8") as f:
        content = json.load(f)

    chunks = content["chunks"]
    print(f"[{file_no}/{len(json_files)}] {json_file} - {len(chunks)} chunks")

    for start in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[start:start + BATCH_SIZE]
        embeddings = create_embedding([c["text"] for c in batch])

        for chunk, emb in zip(batch, embeddings):
            chunk["chunk_id"] = chunk_id
            chunk["embedding"] = emb
            chunk["source_file"] = json_file
            chunk_id += 1
            my_dicts.append(chunk)

    #print(f"   done. total so far: {len(my_dicts)} | elapsed: {time.time() - start_time:.0f}s")

df = pd.DataFrame.from_records(my_dicts)
print(df)
# joblib.dump(df,'embedding.joblib')


# print(df.columns.to_list())
#print("Total chunks embedded:", len(df))

# Save so you never have to re-embed
#df.to_pickle("embeddings.pkl")
# later load with: df = pd.read_pickle("embeddings.pkl")

