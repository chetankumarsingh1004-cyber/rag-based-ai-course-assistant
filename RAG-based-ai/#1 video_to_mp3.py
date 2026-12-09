import os
import re
import subprocess

folder = r"C:\Users\chetan kumar singh\data-science-python\RAG-based-ai\videos"
audio_folder = r"C:\Users\chetan kumar singh\data-science-python\RAG-based-ai\audios"

# Create audios folder if it doesn't exist
os.makedirs(audio_folder, exist_ok=True)

videos = []

for filename in os.listdir(folder):

    if filename.lower().endswith(".webm"):

        # Get tutorial number
        match = re.search(r"tutorial#(\d+)", filename, re.IGNORECASE)

        if match:

            tutorial_no = int(match.group(1))

            # Keep original filename for FFmpeg input
            original_filename = filename

            # Remove .webm
            name = os.path.splitext(filename)[0]

            # Remove Sigma Web Development Course + tutorial information
            name = re.sub(
                r"\s*sigma web development course.*?tutorial#\d+\s*[-]?\s*",
                "",
                name,
                flags=re.IGNORECASE
            )

            # Remove CodeWithHarry and everything after it
            name = re.sub(
                r"\s*CodeWithHarry.*",
                "",
                name,
                flags=re.IGNORECASE
            )

            # Clean spaces
            name = re.sub(r"\s+", " ", name).strip()

            videos.append(
                (tutorial_no, original_filename, name)
            )


# Sort videos by tutorial number
videos.sort()

# Convert each video to MP3
for tutorial_no, original_filename, name in videos:

    print(f"Tutorial {tutorial_no}: {name}")

    # Actual video file
    input_file = os.path.join(folder, original_filename)

    # Desired audio filename
    output_file = os.path.join(
        audio_folder,
        f"{tutorial_no}_{name}.mp3"
    )

    subprocess.run([
        "ffmpeg",
        "-i", input_file,
        "-vn",
        "-codec:a", "libmp3lame",
        output_file
    ])

    print(f"Created: {output_file}")