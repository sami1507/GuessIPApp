import ipaddress
import sys
import tkinter as tk
from tkinter import ttk


APP_TITLE = "IP Inspector"
APP_SUBTITLE = "Check whether an IP address is Private, Public, or something special"


class IPInspector(ttk.Frame):
    def __init__(self, master: tk.Tk) -> None:
        super().__init__(master, padding=(16, 16, 16, 16))
        self.master.title(APP_TITLE)
        self.master.minsize(520, 420)
        self.master.configure(bg="#0f172a")  # slate-900

        # Theme state
        self.theme = "dark"
        self._themes = {
            "dark": {
                "root_bg": "#0f172a",
                "card_bg": "#111827",
                "text": "#e5e7eb",
                "muted": "#94a3b8",
                "entry_bg": "#0b1220",
                "entry_bg_active": "#0d1426",
                "primary": "#2563eb",
                "primary_active": "#1d4ed8",
                "disabled": "#334155",
                "badge_bg": "#0b1220",
                "detail_text": "#cbd5e1",
            },
            "light": {
                "root_bg": "#f8fafc",
                "card_bg": "#ffffff",
                "text": "#0f172a",
                "muted": "#475569",
                "entry_bg": "#ffffff",
                "entry_bg_active": "#f1f5f9",
                "primary": "#2563eb",
                "primary_active": "#1d4ed8",
                "disabled": "#cbd5e1",
                "badge_bg": "#e2e8f0",
                "detail_text": "#334155",
            },
        }

        self._init_style()
        self._build_ui()

    # ---------- UI ----------
    def _init_style(self) -> None:
        style = ttk.Style()
        # Use clam theme for better customisation across platforms
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        c = self._themes[self.theme]
        self.master.configure(bg=c["root_bg"])  # sync window bg

        style.configure("Root.TFrame", background=c["root_bg"])
        style.configure("Card.TFrame", background=c["card_bg"], relief="flat")
        style.configure("Header.TLabel", background=c["root_bg"], foreground=c["text"], font=("Segoe UI", 20, "bold"))
        style.configure("Subheader.TLabel", background=c["root_bg"], foreground=c["muted"], font=("Segoe UI", 10))
        style.configure("TLabel", background=c["card_bg"], foreground=c["text"])
        style.configure("Subtle.TLabel", background=c["card_bg"], foreground=c["muted"], font=("Segoe UI", 9))
        style.configure("TEntry", fieldbackground=c["entry_bg"], foreground=c["text"], insertcolor=c["text"])
        style.map("TEntry", fieldbackground=[("active", c["entry_bg_active"])])
        style.configure("Primary.TButton", background=c["primary"], foreground="white", padding=(14, 8))
        style.map(
            "Primary.TButton",
            background=[("active", c["primary_active"]), ("disabled", c["disabled"])],
            foreground=[("disabled", c["muted"])],
        )
        style.configure("Ghost.TButton", background=c["entry_bg"], foreground=c["text"], padding=(14, 8))
        style.map("Ghost.TButton", background=[("active", c["entry_bg_active"])])
        style.configure("Verdict.TLabel", background=c["card_bg"], foreground=c["text"], font=("Segoe UI", 18, "bold"))
        style.configure("Detail.TLabel", foreground=c["detail_text"], background=c["card_bg"])
        style.configure("Badge.TLabel", background=c["badge_bg"], foreground=c["detail_text"], padding=(8, 2))

    def _apply_theme(self) -> None:
        # Re-apply styles with the current theme
        self._init_style()
        # Also refresh text colors that may not auto-update
        # Force reconfiguration for verdict and detail labels
        self.verdict.configure(style="Verdict.TLabel")
        for child in self.badge_frame.winfo_children():
            child.configure(style="Badge.TLabel")

    def _build_ui(self) -> None:
        root = ttk.Frame(self.master, style="Root.TFrame")
        root.pack(fill=tk.BOTH, expand=True)

        # Header section
        header = ttk.Frame(root, style="Root.TFrame")
        header.pack(fill=tk.X, pady=(4, 12))
        topbar = ttk.Frame(header, style="Root.TFrame")
        topbar.pack(fill=tk.X)
        ttk.Label(topbar, text=APP_TITLE, style="Header.TLabel").pack(side=tk.LEFT, anchor=tk.W)
        controls = ttk.Frame(topbar, style="Root.TFrame")
        controls.pack(side=tk.RIGHT)
        self.theme_var = tk.StringVar(value=self.theme)
        ttk.Button(controls, text="Toggle Theme", style="Ghost.TButton", command=self._toggle_theme).pack(side=tk.RIGHT)
        ttk.Label(header, text=APP_SUBTITLE, style="Subheader.TLabel").pack(anchor=tk.W, pady=(6, 0))

        # Card container
        card = ttk.Frame(root, style="Card.TFrame", padding=16)
        card.pack(fill=tk.BOTH, expand=True, pady=(6, 0))

        # Input Row
        input_row = ttk.Frame(card, style="Card.TFrame")
        input_row.pack(fill=tk.X)

        self.ip_var = tk.StringVar()
        entry = ttk.Entry(input_row, textvariable=self.ip_var, font=("Segoe UI", 12))
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        entry.focus_set()
        entry.bind("<Return>", lambda _e: self.on_check())

        ttk.Button(input_row, text="Check", style="Primary.TButton", command=self.on_check).pack(side=tk.LEFT, padx=(8, 0))
        ttk.Button(input_row, text="Clear", style="Ghost.TButton", command=self.on_clear).pack(side=tk.LEFT, padx=(8, 0))
        ttk.Button(input_row, text="Copy Result", style="Ghost.TButton", command=self._copy_result).pack(side=tk.LEFT, padx=(8, 0))

        # Helper hint
        ttk.Label(card, text="Tip: Try 192.168.1.10 (Private) or 2001:db8::1 (IPv6 example)", style="Subtle.TLabel").pack(anchor=tk.W, pady=(8, 0))

        # Result Section
        self.verdict = ttk.Label(card, style="Verdict.TLabel", text="")
        self.verdict.pack(anchor=tk.W, pady=(16, 6))

        badges = ttk.Frame(card, style="Card.TFrame")
        badges.pack(fill=tk.X)
        self.badge_frame = badges

        # Details grid
        details = ttk.Frame(card, style="Card.TFrame")
        details.pack(fill=tk.X, pady=(12, 0))
        self.detail_vars = {
            "Address": tk.StringVar(value="-"),
            "Version": tk.StringVar(value="-"),
            "Scope": tk.StringVar(value="-"),
            "Special": tk.StringVar(value="-"),
            "Notes": tk.StringVar(value="-"),
        }
        for i, (k, v) in enumerate(self.detail_vars.items()):
            ttk.Label(details, text=f"{k}", width=12).grid(row=i, column=0, sticky=tk.W, pady=4)
            ttk.Label(details, textvariable=v, style="Detail.TLabel").grid(row=i, column=1, sticky=tk.W, pady=4)

        # Footer credit
        footer = ttk.Frame(root, style="Root.TFrame")
        footer.pack(fill=tk.X, pady=(10, 0))
        ttk.Label(footer, text="Press Enter to check. Uses Python's ipaddress library.", style="Subheader.TLabel").pack(anchor=tk.W)

    # ---------- Actions ----------
    def on_clear(self) -> None:
        self.ip_var.set("")
        self.verdict.configure(text="")
        for c in self.badge_frame.winfo_children():
            c.destroy()
        for v in self.detail_vars.values():
            v.set("-")
        self.last_info = None

    def on_check(self) -> None:
        raw = self.ip_var.get().strip()
        if not raw:
            self._show_invalid("Please type an IP address")
            return
        try:
            ip_obj = ipaddress.ip_address(raw)
        except ValueError:
            self._show_invalid("Invalid IP address")
            return

        info = self._analyze_ip(ip_obj)
        self._show_result(info)

    # ---------- Logic ----------
    def _analyze_ip(self, ip_obj: ipaddress._BaseAddress) -> dict:
        version = 6 if ip_obj.version == 6 else 4

        # IPv4-mapped addresses have the same scope as their IPv4 counterpart.
        address = getattr(ip_obj, "ipv4_mapped", None) or ip_obj
        notes = []
        private_ranges = ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")
        private = next((block for block in private_ranges if address in ipaddress.ip_network(block)), None)
        if address.is_unspecified:
            scope = "Unspecified"
        elif address.is_loopback:
            scope = "Loopback"
            notes.append("Loopback interface")
        elif address.is_multicast:
            scope = "Multicast"
            notes.append("Multicast address")
        elif address.is_link_local:
            scope = "Link-Local"
            notes.append("Link-Local scope")
        elif address in ipaddress.ip_network("100.64.0.0/10"):
            scope = "Shared"
            notes.append("Shared address space (100.64.0.0/10)")
        elif private:
            scope = "Private"
            notes.append("RFC1918: " + private)
        elif address in ipaddress.ip_network("fc00::/7"):
            scope = "Private"
            notes.append("ULA: fc00::/7")
        elif address.is_reserved:
            scope = "Reserved"
        elif address.is_global:
            scope = "Public"
        else:
            scope = "Special"
        categories = ["Global" if scope == "Public" else scope]

        return {
            "address": str(ip_obj),
            "version": version,
            "categories": categories,
            "scope": scope,
            "notes": ", ".join(notes) if notes else "-",
        }

    # ---------- Presentation ----------
    def _show_invalid(self, message: str) -> None:
        self.verdict.configure(text=message)
        for c in self.badge_frame.winfo_children():
            c.destroy()
        self.detail_vars["Address"].set("-")
        self.detail_vars["Version"].set("-")
        self.detail_vars["Scope"].set("-")
        self.detail_vars["Special"].set("-")
        self.detail_vars["Notes"].set("-")
        self.last_info = None

    def _show_result(self, info: dict) -> None:
        verdict = f"{info['scope']} IP Address"
        self.verdict.configure(text=verdict)

        # Badges
        for c in self.badge_frame.winfo_children():
            c.destroy()
        for tag in info["categories"]:
            self._add_badge(tag)

        # Details
        self.detail_vars["Address"].set(info["address"])
        self.detail_vars["Version"].set(str(info["version"]))
        self.detail_vars["Scope"].set(info["scope"])
        self.detail_vars["Special"].set(", ".join(info["categories"]) if info["categories"] else "-")
        self.detail_vars["Notes"].set(info["notes"])
        self.last_info = {**info, "verdict": verdict}

    def _add_badge(self, text: str) -> None:
        lbl = ttk.Label(self.badge_frame, text=text, style="Badge.TLabel")
        lbl.pack(side=tk.LEFT, padx=(0, 8))

    def _toggle_theme(self) -> None:
        self.theme = "light" if self.theme == "dark" else "dark"
        self._apply_theme()

    def _copy_result(self) -> None:
        if not getattr(self, "last_info", None):
            self.master.clipboard_clear()
            self.master.clipboard_append("No result to copy")
            return
        info = self.last_info
        text = f"{info['address']} - {info['verdict']} ({', '.join(info['categories'])})"
        self.master.clipboard_clear()
        self.master.clipboard_append(text)


def main() -> int:
    root = tk.Tk()
    app = IPInspector(root)
    app.pack(fill=tk.BOTH, expand=True)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
