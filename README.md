# IP Address Checker

A simple and modern Tkinter application for checking the type of an IP address: private, public, or special (loopback, multicast, link-local, etc.).

## Features
- Clean and modern UI with a dark theme using `ttk`.
- Press Enter to run a quick check.
- Display icons for special IP categories.
- Helpful notes for common ranges (e.g., RFC1918, ULA).

## Requirements
- Python 3.8+
- Uses only standard libraries (`ipaddress`, `tkinter`). No additional installations required.

## Run
```bash
python main.py
```

On Windows, you can also right-click the `main.py` file and open it with Python.

## Tips
- You can paste IPv4 or IPv6 addresses.
- The app shows categories such as: Private, Loopback, Multicast, Reserved, Link-Local, and Public, depending on the address.

## Project Structure
- `main.py` – Main application entry point.
- `README.md` – This file.
