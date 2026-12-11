# Assignment 1: Host a Python Web Application Locally and Expose It Using ngrok

**Public URL:** https://lorrie-pseudohistoric-lauretta.ngrok-free.dev
(This URL works only while both the Flask app and the ngrok tunnel are running on my machine.)

## Project structure

```
Assignment-1/
├── app.py              # Flask application (/ and /about)
├── requirements.txt    # Pinned dependencies (Flask 3.1.3)
├── screenshots/        # Submission screenshots
└── venv/               # Python virtual environment (not submitted)
```

## Task 1: Prepare the environment

```bash
python3 --version                 # Python 3.12.3
mkdir -p "Assignment-1" && cd "Assignment-1"
python3 -m venv venv              # create virtual environment
source venv/bin/activate          # activate it
pip --version                     # pip 24.0 (inside the venv)
pip install flask
pip freeze > requirements.txt
```

Note: pip was not installed system-wide on this machine (`No module named pip`).
`python3 -m venv` bootstraps pip into the virtual environment, so pip is
available once the venv is activated.

## Task 2: The Flask application

`app.py` defines two routes:

| Endpoint | Content |
|----------|---------|
| `/`      | Custom welcome message, the host name used to reach the page, the client IP as seen by the app, server time |
| `/about` | Description of the app, framework, Python version, listening address, list of endpoints |

The app listens on `0.0.0.0:5000`:

```python
app.run(host="0.0.0.0", port=5000)
```

`0.0.0.0` makes Flask accept connections on every network interface. With the
default `127.0.0.1`, the app would answer only on localhost, and access through
the private IP would fail.

Run it:

```bash
source venv/bin/activate
python app.py
```

## Task 3: Access through localhost and the private IP

Find the local IP address:

```bash
hostname -I        # Linux  -> 192.168.0.106 (Wi-Fi/LAN address)
ip addr show       # Linux, detailed
ipconfig           # Windows
```

| URL | Result |
|-----|--------|
| http://localhost:5000/ | 200, homepage |
| http://localhost:5000/about | 200, about page |
| http://192.168.0.106:5000/ | 200, homepage |
| http://192.168.0.106:5000/about | 200, about page |

The private IP URL also works from a phone or laptop on the same Wi-Fi network,
provided the firewall allows port 5000 (`sudo ufw allow 5000/tcp` if ufw is enabled).

## Task 4: Install and configure ngrok

```bash
# Install (Linux): download from https://ngrok.com/download, or:
curl -sSL https://ngrok-agent.s3.amazonaws.com/ngrok.asc | sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null
echo "deb https://ngrok-agent.s3.amazonaws.com buster main" | sudo tee /etc/apt/sources.list.d/ngrok.list
sudo apt update && sudo apt install ngrok

# Authenticate with the token from https://dashboard.ngrok.com/get-started/your-authtoken
ngrok config add-authtoken <YOUR_AUTHTOKEN>

# Verify
ngrok version          # ngrok version 3.39.1
ngrok config check     # Valid configuration file at ~/.config/ngrok/ngrok.yml
```

## Task 5: Expose the application to the internet

Terminal 1:

```bash
source venv/bin/activate
python app.py
```

Terminal 2:

```bash
ngrok http 5000
```

ngrok prints the forwarding line:

```
Forwarding   https://lorrie-pseudohistoric-lauretta.ngrok-free.dev -> http://localhost:5000
```

The public URL can also be read from the agent's local API:

```bash
curl -s http://127.0.0.1:4040/api/tunnels
```

Results:

| URL | Result |
|-----|--------|
| https://lorrie-pseudohistoric-lauretta.ngrok-free.dev/ | 200, homepage |
| https://lorrie-pseudohistoric-lauretta.ngrok-free.dev/about | 200, about page |

On the free plan, browsers first see an ngrok warning page ("You are about to
visit..."). Clicking **Visit Site** loads the app. Tools such as curl skip it, as
does any request with the `ngrok-skip-browser-warning` header.

Through ngrok, the homepage shows the client IP as `127.0.0.1`. This is expected:
the connection Flask receives comes from the local ngrok agent, not directly from
the visitor. ngrok passes the visitor's real IP in the `X-Forwarded-For` header.

## Task 6: Testing and troubleshooting

| # | Action | Observed result |
|---|--------|-----------------|
| 1 | Stop the Flask app (Ctrl+C), open the public URL | **502 Bad Gateway, `ERR_NGROK_8012`**: "Traffic successfully made it to the ngrok agent, but the agent failed to establish a connection to the upstream web service at localhost:5000." The tunnel is up but nothing is listening on port 5000. localhost:5000 also refuses connections. |
| 2 | Restart the Flask app | Public URL and localhost return 200 again immediately. ngrok did not need a restart. |
| 3 | Stop the ngrok tunnel (Ctrl+C), open the public URL | **404, `ERR_NGROK_3200`**: "The endpoint ... is offline." The app still works on localhost:5000, and the inspector at 127.0.0.1:4040 is gone. |
| 4 | Restart ngrok (`ngrok http 5000`) | Tunnel online again, public URL returns 200. |
| 5 | Did the public URL change? | **No.** It stayed `https://lorrie-pseudohistoric-lauretta.ngrok-free.dev`. ngrok free accounts are assigned one static development domain that is reused on every restart. With older ngrok versions, or anonymous use, each restart produced a new random URL. A custom or reserved domain is a paid feature. |

Troubleshooting summary:

- `ERR_NGROK_8012` (502): the tunnel works but the local app is down or on another port. Start the app, or check that the port in `ngrok http <port>` matches.
- `ERR_NGROK_3200` (404): the ngrok agent is not running. Start `ngrok http 5000`.
- Works on localhost but not on the private IP: the app is bound to `127.0.0.1` instead of `0.0.0.0`, or the firewall blocks the port.
- `Address already in use`: another process holds port 5000. Find it with `ss -ltnp | grep 5000`.

### Localhost vs private IP vs public URL

| | Localhost (`127.0.0.1`) | Private IP (`192.168.0.106`) | Public URL (ngrok) |
|---|---|---|---|
| Who can reach it | Only this machine | Devices on the same LAN/Wi-Fi | Anyone on the internet |
| Where the address comes from | Loopback interface, built into every OS | Assigned by the home router via DHCP (RFC 1918 range) | Assigned by ngrok, hosted on ngrok's servers |
| Traffic leaves the machine? | No | Only to the local network | Yes, via ngrok's cloud |
| Routable on the internet? | No | No, hidden behind the router's NAT | Yes |
| HTTPS | No | No | Yes, ngrok terminates TLS |

The router's public IP is shared by every device in the home network. Inbound
connections to it are dropped unless port forwarding is configured on the router.
ngrok avoids the need for that.

## How ngrok makes a local application accessible over the internet

A home computer normally cannot be reached from the internet. It only has a
private IP address, and the router's NAT and firewall block unsolicited inbound
connections. ngrok works around this with a **reverse tunnel**:

1. When `ngrok http 5000` starts, the ngrok agent on my machine opens an
   **outbound**, encrypted TLS connection to ngrok's cloud servers. Routers and
   firewalls allow outbound connections, so no port forwarding is needed.
2. ngrok's cloud assigns a public HTTPS address
   (`https://lorrie-pseudohistoric-lauretta.ngrok-free.dev`) and associates it
   with that tunnel.
3. When someone opens the public URL, their request reaches ngrok's edge server,
   which sends it back down the already-open tunnel to the agent on my machine.
4. The agent forwards the request to `http://localhost:5000`, where Flask handles
   it, and sends the response back up the tunnel to the visitor.

```
Visitor's browser ──HTTPS──> ngrok cloud (public URL)
                                  │
                       existing outbound tunnel (TLS)
                                  │
                                  ▼
                      ngrok agent on my machine ──HTTP──> Flask on localhost:5000
```

Because the app only ever receives connections from the local ngrok agent, it
sees the client IP as `127.0.0.1`. Both pieces must be running: if Flask stops,
ngrok returns a 502 (`ERR_NGROK_8012`), and if the agent stops, the public URL
goes offline (`ERR_NGROK_3200`).

## Screenshots

| File | Shows |
|------|-------|
| `screenshots/01-terminal-flask-running.png` | Flask app running in the terminal |
| `screenshots/02-localhost-home.png` | Homepage at http://localhost:5000 |
| `screenshots/02-localhost-about.png` | /about at http://localhost:5000/about |
| `screenshots/03-local-ip-home.png` | Homepage through the private IP 192.168.0.106:5000 |
| `screenshots/04-ngrok-public-home.png` | Homepage through the ngrok public URL |
| `screenshots/04-ngrok-public-about.png` | /about through the ngrok public URL |
| `screenshots/05-ngrok-terminal-tunnel.png` | ngrok terminal showing the active tunnel |
| `screenshots/05-ngrok-web-inspector.png` | ngrok web inspector (127.0.0.1:4040) listing the requests |
| `screenshots/06-app-stopped-ERR_NGROK_8012.png` | Public URL with the Flask app stopped |
| `screenshots/07-ngrok-stopped-ERR_NGROK_3200.png` | Public URL with the ngrok tunnel stopped |
