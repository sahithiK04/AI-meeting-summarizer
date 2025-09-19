import os
import openai
from pytube import YouTube
from pydub import AudioSegment
import streamlit as st

openai.api_key = "YOUR_API_KEY"  # Replace with your OpenAI API key



def download_youtube_audio(url, filename="yt_audio.mp3"):
    yt = YouTube(url)
    stream = yt.streams.filter(only_audio=True).first()
    stream.download(filename="yt_video.mp4")
    audio = AudioSegment.from_file("yt_video.mp4")
    audio.export(filename, format="mp3")
    return filename



def transcribe_audio(file_path):
    with open(file_path, "rb") as f:
        transcript = openai.Audio.transcriptions.create(
            model="whisper-1",
            file=f
        )
    return transcript.text



def summarize_text(text):
    prompt = f"""
    Summarize the following transcript into 5-7 bullet points.
    Then extract clear action items as a checklist.

    Transcript:
    {text}
    """

    response = openai.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message["content"]



st.set_page_config(page_title="AI Meeting & YouTube Summarizer", page_icon="🎤", layout="wide")
st.title("🎤 AI Meeting & YouTube Summarizer with Action Items")

option = st.radio("Choose input type:", ["YouTube Link", "Upload Audio File", "Paste Transcript"])

if option == "YouTube Link":
    yt_url = st.text_input("Enter YouTube URL:")
    if st.button("Process"):
        st.info("Downloading & processing audio...")
        file_path = download_youtube_audio(yt_url)
        transcript = transcribe_audio(file_path)
        summary = summarize_text(transcript)
        st.subheader("✅ Summary & Action Items")
        st.write(summary)

elif option == "Upload Audio File":
    audio_file = st.file_uploader("Upload Audio File", type=["mp3", "wav", "m4a"])
    if audio_file is not None and st.button("Process"):
        with open("uploaded.mp3", "wb") as f:
            f.write(audio_file.read())
        st.info("Transcribing audio...")
        transcript = transcribe_audio("uploaded.mp3")
        summary = summarize_text(transcript)
        st.subheader("✅ Summary & Action Items")
        st.write(summary)

elif option == "Paste Transcript":
    transcript = st.text_area("Paste your meeting transcript here:")
    if st.button("Summarize"):
        summary = summarize_text(transcript)
        st.subheader("✅ Summary & Action Items")
        st.write(summary)
