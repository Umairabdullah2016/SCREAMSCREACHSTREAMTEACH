import streamlit as st
from streamlit_webrtc import webrtc_streamer, WebRtcMode

st.title("PC to Phone Stream")

webrtc_streamer(
    key="screen-share",
    mode=WebRtcMode.SENDRECV,
    media_stream_constraints={"video": True, "audio": False},
)
