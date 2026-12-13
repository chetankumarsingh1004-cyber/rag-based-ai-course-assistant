#  RAG-Based AI Course Assistant

An AI-powered lecture search system built using **Retrieval-Augmented Generation (RAG)** that helps students quickly locate specific topics within lengthy course videos.

Instead of manually searching through hours of lectures, users can simply enter a topic and get the **relevant video number and starting timestamp** where that topic is covered.

# Problem Statement

Students often spend considerable time searching through lengthy online courses to find a particular concept or topic. Manually watching multiple videos and locating the exact starting point of a topic makes revision time-consuming and inefficient.

This project solves this problem by using semantic search and Retrieval-Augmented Generation techniques to identify the relevant lecture and its starting timestamp.

# Proposed Solution

The system processes course content and creates searchable text representations using embeddings. When a user searches for a topic, the system retrieves the most relevant content and identifies the corresponding lecture video number and timestamp.

The output is limited to:
- Relevant video number
- Starting timestamp of the requested topic

# Demo images and videos
GitHub - https://github.com/chetankumarsingh1004-cyber/rag-based-ai-course-assistant/tree/main/images%20and%20videos


# Key Features

- **Topic-Based Search:** Search for any topic covered in the course.
- **Semantic Search:** Find relevant content based on meaning rather than exact keyword matching.
- **Video Identification:** Identify which lecture video contains the requested topic.
- **Timestamp Retrieval:** Locate the timestamp where the topic starts.
- **Efficient Learning:** Navigate directly to relevant portions of lengthy lectures.

# Technology Stack

- Programming Language: Python
- Architecture:Retrieval-Augmented Generation (RAG)
- Embedding Model: BGE-M3
- Local Model Runtime: Ollama
- Core Concepts: Text Processing, Embeddings, Vector Search, Semantic Retrieval

#Project Workflow

1. Course video content is processed into searchable text.
2. Text is divided into smaller chunks.
3. Embeddings are generated using BGE-M3.
4. The embeddings are stored in a searchable vector database.
5. The user enters a topic.
6. Semantic retrieval identifies the most relevant content.
7. The system returns the corresponding video number and starting timestamp.

 Example Output

User Query:

Backpropagation

System Output:

text
Video Number: 07
Timestamp: 12:35

 Project Objective

The main objective is to make online learning more efficient by reducing the time students spend searching for specific concepts in lengthy lecture videos.

 Future Improvements

- Support for multiple courses.
- Improved timestamp accuracy.
- Support for additional video formats.
- More efficient semantic retrieval.

 Author

Chetan Kumar Singh

B.Tech – Artificial Intelligence and Data Science

GitHub: https://github.com/chetankumarsingh-cyber

---


⭐ If you find this project useful, consider giving the repository a star!
