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

## Release checks

Run `python -m unittest discover -v` and `python main.py`. Check that 100.64.0.1 shows Shared, ::1 shows Loopback, and an invalid entry clears previous results. Toggle both themes and copy a result. No network requests, credentials or data migration are needed. Restore the previous script to roll back.

The checker limits its private-range notes to RFC 1918 and [IPv6 unique local addresses](https://www.iana.org/assignments/iana-ipv6-special-registry/iana-ipv6-special-registry.xhtml). Other flags depend on the installed Python [ipaddress module](https://docs.python.org/3/library/ipaddress.html). The result describes an address category and cannot establish connectivity.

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
