import streamlit as st
import subprocess
import os
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound
from openai import OpenAI
from agents import Agent

#streamlit page configuration
st.set_page_config(page_title="Youtube notes maker", page_icon=":robot_face:")
st.title("Youtube Study Notes Generator")

api_key = st.text_input("Enter your OpenAI API key:", type="password")
video_url = st.text_input("Enter the YouTube video URL:")

if st.button("Generate Notes"):
    if not api_key:
        st.error("Please enter your OpenAI API key.")
    elif not video_url:
        st.error("Please enter a valid YouTube video URL.")
    else:
        try:
            if "v=" in video_url:
                video_id = video_url.split("v=")[1].split("&")[0]
            elif "youtu.be/" in video_url:
                video_id = video_url.split("youtu.be/")[1].split("?")[0]
            else:
                st.error("Invalid YouTube URL format.")
                st.stop()
                
            tranascript_text = None
            
            # Whisper fallback if no transcript
            
            if not tranascript_text:
                st.info("Downloading audio....")
                subprocess.run(["yt-dlp", "-f", "bestaudio", "-o", "audio.mp3", video_url], check=True)

                # Initialize OpenAI client
                client = OpenAI(api_key=api_key)
                
                #Transcribe whisper
                st.info("Transcribing audio with Whisper...")
                with open("audio.mp3", "rb") as audio_file:
                    transcript = client.audio.transcriptions.create(
                        model = "whisper-1",
                        file=audio_file,
                    )
                transcript_text = transcript.text
                st.success("Transcription completed using Whisper.")
            
            # Generate notes using Agent
            client = OpenAI(api_key=api_key)
            study_agent = Agent(client=client)
        except (TranscriptsDisabled, NoTranscriptFound):
            st.error("Transcripts are disabled or not found for this video.")
        except Exception as e:
            st.error(f"An error occurred: {e}")