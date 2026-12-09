import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import requests
import joblib
import time
# from openai import OpenAI
from config import api_key


#client = OpenAI(api_key=api_key)


df = joblib.load('embedding.joblib')

OLLAMA_URL = "http://localhost:11434/api/embed"
MODEL = "bge-m3"
BATCH_SIZE = 16          # try 8 if you get errors, 32 if you have a good GPU
JSON_DIR = "jsons"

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

def inference(prompt):
    r = requests.post("http://localhost:11434/api/generate", json ={
        # "model": "deepseek-r1",
        # "model": "deepseek-r1",
        "model": "llama3.2",
        "prompt": prompt,
        "stream": False
    })

    response = r.json()
    print(response)
    return response

# def inference_openai(prompt):
#     response = client.responses.create(
#         model= "gpt-5.6-luna",
#         input = 'tell me a three sentence bedtime story about a unicorn'
#     )


    # return response.output_text






incoming_query = input("Ask a Question : ")
question_embedding = create_embedding([incoming_query])[0]
# print(question_embedding)

#find similarity of question embedding with other embeddings
# print(np.vstack(df['embedding'].values))
# print(np.vstack(df['embedding'].shape))
similarities = cosine_similarity(np.vstack(df['embedding']),[question_embedding]).flatten()
#print(similarities)
top_results = 5
max_indx =similarities.argsort()[::-1][0:top_results]

#print(max_indx)
new_df = df.loc[max_indx]
#print(new_df[['title','number','text']])




prompt = f'''I am teaching web development using Sigma web development course. Here are video subtitle chunks containing video title ,video number,start time in second,
end time in seconds, the text at that time :


{new_df[['title',"number",'start','end','text']].to_json(orient ="records")}

-------------------------------------------


"{incoming_query}"
User asked this question related to the video chunks, you have to answer in human way(dont mention the above format, its just for you) where and how much
content is taught where(in which video and at what timestamp ) and guide the user to go to that
particular video. If user ask unrelated question, tell him that you can can only answer
questions related to the course
'''
with open ('prompt.txt', 'w') as f:
    f.write(prompt)


response = inference(prompt)["response"]
print(inference)

# response = inference_openai(prompt)

with open ('response.txt', 'w') as f:
    f.write(response)



# for index ,item in new_df.iterrows():
#     print(index, item["title"],item['number'],item['text'],item['start'],item['end'])