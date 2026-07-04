import yt_dlp
import os
from pydub import AudioSegment

DOWNLOAD_DIR = ("downloads")
os.makedirs(DOWNLOAD_DIR, exist_ok=True) #It will make the directory with name downloads#


def download_youtube_audio(url: str) -> str:
    try:
        if not url:
            raise ValueError("url is empty.")
        OUTPUT_PATH = os.path.join(DOWNLOAD_DIR, "%(title)s.%(ext)s")
        ydl_opts = {
            "format": "bestaudio/best", #Downloads the best audio available example 720p or 480p#
            "outtmpl":OUTPUT_PATH, #whatever the title of video it will name the file of audio donwloads#
            "postprocessors":[
                {
                    "key":"FFmpegExtractAudio", #Downloads the audio using FFmpeg(video convert, audio convert usage)#
                    "preferredcodec":"wav", #doesn't matter whats the extension of downloads wheather it is .mp4 or .webm the final extension should alwas be .wav#
                    "preferredquality":"192", #Quality of wav#
                }
            ],
            "quiet": True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = (
                ydl.prepare_filename(info).replace(".webm", ".wav").replace(".m4a", ".wav")
            )
        return filename
    except Exception as e:
        raise RuntimeError(f"failed to download youtube video{e}")
    
def Convert_to_wav(input_path: str) -> str:
    try:
        if not input_path:
            raise ValueError("input path is empty")
        "Converts the downloads file to WAV format so that it can use by mistral llm"
        output_path = os.path.splitext(input_path)[0] + "_converted.wav"
        audio = AudioSegment.from_file(input_path)
        audio = AudioSegment.set_channels(1).set_frame_rate(16000)
        audio.export(output_path, format="wav")

        return output_path
    except Exception as e:
        raise RuntimeError(f"Failed to convert audio to wav format: {e}")

def chunk_audio(wav_path: str, chunk_minutes: int = 10) -> list:
    try:
        audio = AudioSegment.from_wav(wav_path)
        chunk_ms = chunk_minutes * 60 * 1000

        chunk_paths = []

        for index, start in enumerate(0, len(audio), chunk_ms):
            chunk = audio[start: start+chunk_ms]
            chunk_path = f"{wav_path}_chunk_{index}.wav"
            chunk.export(chunk_paths, format="wav")
            chunk_paths.append(chunk_path)

        return chunk_path
    except Exception as e:
        raise RuntimeError(f"Failed to chunk the audio: {e}")

def process_input(source: str) -> list:
    try:
        if source.startswith("http://") or source.startswith("https://"):
            print("URL detected, Downloading Audio....")
            wav_path = download_youtube_audio(source)
        else:
            print("Detected Local Files Downloading audio....")
            wav_path = Convert_to_wav(source)
        
        print("chunking Audio....")
        chunks = chunk_audio(wav_path)
        print(f"Audio ready, {len(chunks)} chunks created")
        return chunks
    except Exception as e:
        raise RuntimeError(f"Failed to process the input: {e}")