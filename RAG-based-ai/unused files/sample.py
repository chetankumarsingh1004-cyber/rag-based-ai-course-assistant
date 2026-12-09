import subprocess

subprocess.run([
    "ffmpeg",
    "-i", r"audios\1_Installing VS Code & How Websites Work.mp3",
    "-t", "10",
    "-c", "copy",
    "sample_video.mp3"
])