# football_video_editor_app.py

import streamlit as st
import os
from moviepy.editor import VideoFileClip, concatenate_videoclips, TextClip, CompositeVideoClip, AudioFileClip
from tempfile import NamedTemporaryFile

st.set_page_config(page_title="WOSH FC Video Editor", layout="centered")
st.title("⚽ WOSH FC Smart Video Editor")

# Upload video
video_file = st.file_uploader("Upload a football video", type=["mp4", "mov", "avi"])

# Upload logo
logo_file = st.file_uploader("Upload WOSH FC logo (PNG)", type=["png"])

# Upload voiceover
voiceover = st.file_uploader("Upload voiceover (optional)", type=["mp3", "wav"])

# Upload background music
bg_music = st.file_uploader("Upload background music (optional)", type=["mp3", "wav"])

# Text overlay
text_overlay = st.text_input("Text to overlay (e.g. Score, Player names)")

# Trimming controls
st.markdown("### Manual Trimming")
start_time = st.number_input("Start time (seconds)", min_value=0.0, value=0.0)
end_time = st.number_input("End time (seconds)", min_value=1.0, value=10.0)

if video_file is not None:
    with NamedTemporaryFile(delete=False, suffix=".mp4") as temp_video:
        temp_video.write(video_file.read())
        temp_video_path = temp_video.name

    st.video(video_file)

    if st.button("✂️ Process Video"):
        clip = VideoFileClip(temp_video_path).subclip(start_time, end_time)

        # Add text overlay if provided
        if text_overlay:
            txt_clip = TextClip(text_overlay, fontsize=24, color='white').set_position(('center', 'bottom')).set_duration(clip.duration)
            clip = CompositeVideoClip([clip, txt_clip])

        # Add logo watermark
        if logo_file is not None:
            with NamedTemporaryFile(delete=False, suffix=".png") as temp_logo:
                temp_logo.write(logo_file.read())
                logo_path = temp_logo.name
            logo = (VideoFileClip(logo_path).resize(height=50).set_position(("right", "top")).set_duration(clip.duration))
            clip = CompositeVideoClip([clip, logo])

        # Add voiceover
        if voiceover is not None:
            with NamedTemporaryFile(delete=False, suffix=".mp3") as temp_audio:
                temp_audio.write(voiceover.read())
                audio_path = temp_audio.name
            audio_clip = AudioFileClip(audio_path)
            clip = clip.set_audio(audio_clip)

        # Add background music (optional)
        if bg_music is not None:
            with NamedTemporaryFile(delete=False, suffix=".mp3") as temp_bg:
                temp_bg.write(bg_music.read())
                music_path = temp_bg.name
            bg_clip = AudioFileClip(music_path).volumex(0.3).set_duration(clip.duration)
            if clip.audio:
                mixed_audio = clip.audio.volumex(0.7).fx(CompositeVideoClip, bg_clip)
                clip = clip.set_audio(mixed_audio)
            else:
                clip = clip.set_audio(bg_clip)

        # Export final video
        output_path = "final_woshfc_video.mp4"
        clip.write_videofile(output_path, codec="libx264", audio_codec="aac")
        st.success("Video processing complete!")
        with open(output_path, "rb") as file:
            st.download_button(label="📥 Download Edited Video", data=file, file_name="WOSHFC_Edited.mp4")
