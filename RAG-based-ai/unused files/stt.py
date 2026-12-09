import whisper
import pickle

model = whisper.load_model("large-v2", device ="cuda")

result = model.transcribe(audio = "audios/12_exercise-1-pure-html-media-playeriotbku.mp3",
                          language = "hi",
                          task = "translate",
                          word_timestamps= False)

print(result[segment])
with open("output.json", "w") as f:
    json.dump(f, result)


