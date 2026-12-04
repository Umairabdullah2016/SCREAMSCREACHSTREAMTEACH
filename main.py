import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Roblox Screen Share", layout="wide")
st.title("Roblox Screen Share")

room_id = st.text_input("Room Code (must match on PC and Phone)", value="roblox-stream-123")
role = st.radio("Select Device:", ["PC (Host / Share Screen)", "Phone (Viewer)"], horizontal=True)

html_code = f"""
<!DOCTYPE html>
<html>
<head>
  <script src="https://unpkg.com/peerjs@1.5.4/dist/peerjs.min.js"></script>
  <style>
    body {{ font-family: sans-serif; color: white; background: transparent; margin: 0; }}
    button {{
      padding: 12px 20px; font-size: 16px; font-weight: bold;
      background: #ff4b4b; color: white; border: none; border-radius: 8px; cursor: pointer;
    }}
    video {{ width: 100%; max-height: 75vh; background: #000; border-radius: 8px; margin-top: 12px; }}
    #status {{ margin-top: 8px; font-size: 14px; color: #ccc; }}
  </style>
</head>
<body>
  <button id="actionBtn">{"Start Screen Share" if "PC" in role else "Connect to Stream"}</button>
  <div id="status">Ready.</div>
  <video id="video" autoplay playsinline muted></video>

  <script>
    const roomId = "{room_id}";
    const isHost = {"true" if "PC" in role else "false"};
    const status = document.getElementById("status");
    const video = document.getElementById("video");
    const btn = document.getElementById("actionBtn");

    if (isHost) {{
      const peer = new Peer(roomId);
      peer.on("open", () => status.innerText = "Room ready. Click 'Start Screen Share' and pick Roblox.");

      btn.onclick = async () => {{
        try {{
          const stream = await navigator.mediaDevices.getDisplayMedia({{
            video: {{ frameRate: 60 }},
            audio: false
          }});
          video.srcObject = stream;
          status.innerText = "Sharing screen! Now open this app on your phone and click Connect.";

          peer.on("call", (call) => {{
            call.answer(stream);
            status.innerText = "Phone connected and watching!";
          }});
        }} catch (err) {{
          status.innerText = "Error: " + err.message;
        }}
      }};
    }} else {{
      const peer = new Peer();
      peer.on("open", () => status.innerText = "Ready to connect. Make sure PC started sharing first.");

      btn.onclick = () => {{
        status.innerText = "Connecting to PC...";
        // Create a dummy canvas stream to initiate the WebRTC call
        const canvas = document.createElement("canvas");
        const call = peer.call(roomId, canvas.captureStream());

        call.on("stream", (remoteStream) => {{
          video.srcObject = remoteStream;
          status.innerText = "Connected! Streaming PC screen.";
        }});
        call.on("error", (err) => status.innerText = "Connection error: " + err.message);
      }};
    }}
  </script>
</body>
</html>
"""

components.html(html_code, height=650)
