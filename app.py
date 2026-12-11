"""Simple Flask web app for Assignment 1: host locally and expose with ngrok."""

import platform
import socket
from datetime import datetime

from flask import Flask, request

app = Flask(__name__)

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 720px; margin: 48px auto; padding: 0 16px; line-height: 1.6; color: #1f2933; }}
    h1 {{ margin-bottom: 4px; }}
    nav a {{ margin-right: 16px; }}
    .box {{ background: #f4f6f8; border-radius: 8px; padding: 12px 16px; margin-top: 16px; }}
    code {{ background: #e4e7eb; padding: 1px 5px; border-radius: 4px; }}
  </style>
</head>
<body>
  <nav><a href="/">Home</a><a href="/about">About</a></nav>
  {body}
</body>
</html>"""


@app.route("/")
def home():
    body = f"""
  <h1>Welcome to my Flask App!</h1>
  <p>Hello! This Python web application is running on my local machine
     and is reachable over the internet through an ngrok tunnel.</p>
  <div class="box">
    <p><strong>You reached this page via:</strong> <code>{request.host}</code></p>
    <p><strong>Your IP as seen by the app:</strong> <code>{request.remote_addr}</code></p>
    <p><strong>Server time:</strong> {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
  </div>
"""
    return PAGE.format(title="Home - Flask App", body=body)


@app.route("/about")
def about():
    body = f"""
  <h1>About This Application</h1>
  <p>This application was built for the DevOps course, Assignment 1:
     <em>Host a Python Web Application Locally and Expose It Using ngrok</em>.</p>
  <div class="box">
    <p><strong>Framework:</strong> Flask</p>
    <p><strong>Python version:</strong> {platform.python_version()}</p>
    <p><strong>Host machine:</strong> {socket.gethostname()}</p>
    <p><strong>Listening on:</strong> <code>0.0.0.0:5000</code> (all network interfaces)</p>
    <p><strong>Endpoints:</strong> <code>/</code> (home), <code>/about</code> (this page)</p>
  </div>
"""
    return PAGE.format(title="About - Flask App", body=body)


if __name__ == "__main__":
    # 0.0.0.0 = accept connections on every interface, so localhost,
    # the machine's private LAN IP, and the ngrok tunnel all work.
    app.run(host="0.0.0.0", port=5000, debug=False)
