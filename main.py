import streamlit as st
import streamlit.components.v1 as components
import pyautogui

# Disable PyAutoGUI's corner fail-safe so fast mouse movements don't crash the script
pyautogui.FAILSAFE = False

st.set_page_config(page_title="Play Roblox via Streamlit", layout="wide")
st.title("Play Roblox via Streamlit")

# Handle incoming mouse/keyboard commands sent via Streamlit query parameters or local socket
query_params = st.query_params
if "click_x" in query_params and "click_y" in query_params:
    w, h = pyautogui.size()
    target_x = int(float(query_params["click_x"]) * w)
    target_y = int(float(query_params["click_y"]) * h)
    pyautogui.click(target_x, target_y)
    st.query_params.clear()

if "key" in query_params:
    pyautogui.press(query_params["key"])
    st.query_params.clear()

room_id = st.text_input("Room Code", value="roblox-play-123")
role = st.radio("Device:", ["PC (Host)", "MacBook / Phone (Controller)"], horizontal=True)

html_code = f"""
<!DOCTYPE html>
<html>
<head>
  <script src="https://unpkg.com/peerjs@1.5.4/dist/peerjs.min.js"></script>
  <style>
    body {{ font-family: sans-serif; color: white; background: transparent; margin: 0; }}
    button {{ padding: 10px 18px; font-size: 15px; font-weight: bold; background: #ff4b4b; color: white; border: none; border-radius: 6px; cursor: pointer; }}
    video {{ width: 100%; max-height: 75vh; background: #000; border-radius: 8px; margin-top: 10px; cursor: crosshair; }}
    #status {{ margin-top: 8px; font-size: 14px; color: #ccc; }}
  </style>
</head>
<body>
  <button id="btn">{"Start Hosting" if "PC" in role else "Connect & Play"}</button>
  <div id="status">Ready.</div>
  <video id="video" autoplay playsinline muted tabindex="0"></video>

  <script>
    const roomId = "{room_id}";
    const isHost = {"true" if "PC" in role else "false"};
    const status = document.getElementById("status");
    const video = document.getElementById("video");
    const btn = document.getElementById("btn");

    if (isHost) {{
      const peer = new Peer(roomId);
      peer.on("open", () => status.innerText = "Host ready. Click 'Start Hosting' and select your Entire Screen.");

      btn.onclick = async () => {{
        const stream = await navigator.mediaDevices.getDisplayMedia({{ video: {{ frameRate: 60 }}, audio: false }});
        video.srcObject = stream;
        status.innerText = "Hosting! Connect from your MacBook now.";

        peer.on("call", (call) => call.answer(stream));
        peer.on("connection", (conn) => {{
          status.innerText = "Controller connected!";
          conn.on("data", (data) => {{
            // Forward clicks and keys to Streamlit backend URL
            const url = new URL(window.parent.location.href);
            if (data.type === "click") {{
              url.searchParams.set("click_x", data.x);
              url.searchParams.set("click_y", data.y);
            }} else if (data.type === "key") {{
              url.searchParams.set("key", data.key);
            }}
            window.parent.history.replaceState(null, "", url);
          }});
        }});
      }};
    }} else {{
      const peer = new Peer();
      btn.onclick = () => {{
        status.innerText = "Connecting...";
        const canvas = document.createElement("canvas");
        const call = peer.call(roomId, canvas.captureStream());
        const conn = peer.connect(roomId);

        call.on("stream", (remoteStream) => {{
          video.srcObject = remoteStream;
          video.focus();
          status.innerText = "Connected! Click the video or press keys to control Roblox.";
        }});

        // Send normalized click coordinates (0.0 to 1.0)
        video.addEventListener("click", (e) => {{
          const rect = video.getBoundingClientRect();
          const x = (e.clientX - rect.left) / rect.width;
          const y = (e.clientY - rect.top) / rect.height;
          conn.send({{ type: "click", x: x.toFixed(4), y: y.toFixed(4) }});
        }});

        // Send keyboard presses (WASD, Space, etc.)
        window.addEventListener("keydown", (e) => {{
          conn.send({{ type: "key", key: e.key.toLowerCase() }});
        }});
      }};
    }}
  </script>
</body>
</html>
"""

components.html(html_code, height=650)
