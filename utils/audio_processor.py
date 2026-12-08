import yt_dlp
from pydub import AudioSegment
import os
DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

def download_yt_audio(url:str)->str:
    output_path=os.path.join(DOWNLOAD_DIR, '%(title)s.%(ext)s')
    ydl_opts={
        "format": 'bestaudio/best',
        "outtmpl":output_path,
        "postprocessors":[
            {
                "key":"FFmpegExtractAudio",
                "preferredcodec":"wav",
                "preferredquality":"192",
            }
        ],
        "quiet":True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info=ydl.extract_info(url, download=True)
        filename=ydl.prepare_filename(info).replace(".webm", ".wav").replace(".m4a", ".wav")
    return filename
    
def convert_audio_to_wav(input_path:str, output_path:str)->str:
    audio=AudioSegment.from_file(input_path)
    audio=audio.set_channels(1).set_frame_rate(16000)
    audio.export(output_path, format="wav")
    return output_path


def chunk_audio(input_path:str, chunk_length:int=600000)->list:
    audio=AudioSegment.from_file(input_path)
    chunks=[]
    for i in range(0, len(audio), chunk_length):
        chunk=audio[i:i+chunk_length]
        chunk_path=f"{os.path.splitext(input_path)[0]}_chunk_{i//chunk_length}.wav"
        chunk.export(chunk_path, format="wav")
        chunks.append(chunk_path)
    return chunks

def process_input(source:str)->list:
    if source.startswith("http://") or source.startswith("https://"):
        print("DETETCED URL, DOWNLOADING AUDIO...")
        audio_path=download_yt_audio(source)
    else:
        print("DETECTED LOCAL FILE, CONVERTING TO WAV...")
        audio_path=source
    wav_path=os.path.splitext(audio_path)[0]+".wav"
    convert_audio_to_wav(audio_path, wav_path)
    chunks=chunk_audio(wav_path)
    print(f"Audio processing complete. Generated {len(chunks)} chunks.")
    return chunks