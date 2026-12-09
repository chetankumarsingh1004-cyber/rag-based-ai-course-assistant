import pickle
import pandas as pd


with open("embeddings.pkl", "rb") as f:
    data = pickle.load(f)

print(type(data))
print(data)