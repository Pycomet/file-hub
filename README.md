# FileHub

A simple, lightweight local network file sharing application. Share files with anyone on your WiFi network through their web browser - no app installation required for recipients.

## Features

- **Web-based file sharing** - Recipients just open a URL in their browser
- **Upload & Download** - Share files both ways
- **Friendly local URL** - Access via `http://filehub.local:8080` (mDNS)
- **Connected devices tracking** - See who's connected to your FileHub
- **Cross-platform** - Works on any device with a browser (phones, tablets, laptops)
- **Dark mode UI** - Clean, modern interface
- **No account required** - Just run and share

## Screenshots

```
┌─────────────────────────────────────────┐
│              FileHub                     │
├─────────────────────────────────────────┤
│  Upload a File                          │
│  [Choose File] [Upload]                 │
├─────────────────────────────────────────┤
│  Shared Files                           │
│  📄 document.pdf         2.4 MB         │
│  📄 photo.jpg            1.1 MB         │
├─────────────────────────────────────────┤
│  ▼ Connected Devices (2)                │
│  💻 Mac     192.168.1.10   Just now     │
│  📱 iPhone  192.168.1.15   2m ago       │
└─────────────────────────────────────────┘
```

## Installation

### Prerequisites

- Python 3.8 or higher

### Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/YOUR_USERNAME/file-hub.git
   cd file-hub
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   python app.py
   ```

4. Open in your browser:
   - `http://localhost:8080` (on host machine)
   - `http://filehub.local:8080` (from other devices on network)
   - `http://<your-ip>:8080` (fallback if mDNS doesn't work)

## Usage

### For the Host (You)

1. Run `python app.py`
2. The terminal will display your access URLs
3. Files you want to share go in the `shared_files/` folder
4. Files uploaded by others also appear in `shared_files/`

### For Recipients (Others on your WiFi)

1. Connect to the same WiFi network
2. Open a browser and go to `http://filehub.local:8080`
3. Download available files or upload their own

## Project Structure

```
file-hub/
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── shared_files/       # Directory for shared files
├── templates/
│   └── index.html      # Web UI template
└── README.md
```

## Configuration

### Changing the Port

Edit `app.py` and modify the port number in the `main()` function:

```python
def main():
    port = 8080  # Change this to your preferred port
```

### Restricting File Types

Edit `app.py` and modify `ALLOWED_EXTENSIONS`:

```python
# Allow only specific file types
ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'gif', 'txt', 'doc', 'docx'}
```

## How It Works

1. **Flask Web Server** - Serves the web interface and handles file operations
2. **mDNS (Zeroconf)** - Advertises `filehub.local` on your local network so devices can find it without knowing your IP address
3. **Device Tracking** - Logs connecting IP addresses and user agents to show connected devices

## Troubleshooting

### "filehub.local" doesn't work

- **macOS/iOS**: Should work out of the box (Bonjour support)
- **Windows**: May need [Bonjour Print Services](https://support.apple.com/kb/DL999) installed
- **Android**: mDNS support varies by device; use the IP address instead
- **Fallback**: Always use `http://<your-ip>:8080` shown in the terminal

### Port already in use

macOS uses port 5000 for AirPlay. The app defaults to port 8080, but if that's also taken:

```bash
# Find what's using the port
lsof -i :8080

# Or change the port in app.py
```

### Files not appearing

- Ensure files are in the `shared_files/` directory
- Refresh the browser page
- Check file permissions

## Security Considerations

- **Local network only** - FileHub is designed for trusted local networks
- **No authentication** - Anyone on your WiFi can access shared files
- **No encryption** - Traffic is not encrypted (HTTP, not HTTPS)
- **Recommended use**: Home networks, small offices, quick file transfers between your own devices

## Dependencies

- [Flask](https://flask.palletsprojects.com/) - Web framework
- [Zeroconf](https://github.com/python-zeroconf/python-zeroconf) - mDNS/DNS-SD implementation

## License

MIT License - feel free to use, modify, and distribute.

## Contributing

Contributions are welcome! Feel free to open issues or submit pull requests.
