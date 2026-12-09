#how to use this RAG AI teaching assitant on your data
#step 1 - Collect your videos
move all your video files to the video folder


#step 2
convert all the video files to mp3 by running video to mp3

#step3
convert all the mp3 files to json by running mp3 to json

#step 4
use the file preprocess_json to convert the jsons files to a dataframe with embedding and save it as joblib pickle

#step5- propmt generatio and feeding to llm
read the joblib file and read it to the memory. then create the relevant prompt as per the user query and feed it to the LLM