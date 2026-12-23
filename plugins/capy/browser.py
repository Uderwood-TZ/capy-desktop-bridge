"""Operate the official Capy UI in its own Chromium desktop instance."""

import ctypes
import csv
from ctypes import wintypes
import json
import os
from pathlib import Path
import socket
import struct
import subprocess
import time

from cdp import CdpError, get_json
from driver import Browser, clean, LOCKED, RouteUnavailable, exact_model
from isolation import DESKTOP_NAME, IsolatedDesktop, input_desktop_name, capy_windows

ROOT = Path(os.environ.get("CAPY_BRIDGE_ROOT", str(Path(os.environ.get("LOCALAPPDATA", Path.home())) / "CapyDesktopBridge")))
STATE = ROOT / "_bridge"





def listeners(pid):
    """Read only loopback TCP listening sockets owned by the verified app."""
    api = ctypes.WinDLL("iphlpapi", use_last_error=True).GetExtendedTcpTable
    api.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.DWORD), wintypes.BOOL,
                    wintypes.ULONG, ctypes.c_int, wintypes.ULONG]
    api.restype = wintypes.DWORD
    size = wintypes.DWORD()
    api(None, ctypes.byref(size), False, socket.AF_INET, 3, 0)
    buf = ctypes.create_string_buffer(size.value)
    if api(buf, ctypes.byref(size), False, socket.AF_INET, 3, 0) != 0:
        raise CdpError("Cannot inspect local DevTools listener ownership.")
    count = struct.unpack_from("<I", buf, 0)[0]
    ports = []
    for index in range(count):
        state, addr, port, _, _, owner = struct.unpack_from("<6I", buf, 4 + index * 24)
        if owner == pid and state == 2 and socket.inet_ntoa(struct.pack("<I", addr)) == "127.0.0.1":
            ports.append(socket.ntohs(port & 0xFFFF))
    return ports


def executable():
    override = os.environ.get("CAPY_EXE")
    if override:
        path = Path(override)
        if path.is_file():
            return path
        raise CdpError("CAPY_EXE does not point to an executable.")
    for parent in (str(Path(os.environ.get("LOCALAPPDATA", Path.home())) / "Programs"), os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)")):
        if parent:
            path = Path(parent) / "Capy" / "Capy.exe"
            if path.is_file():
                return path
    raise CdpError("The official Capy desktop app was not found.")


def verify_desktop():
    if input_desktop_name() == DESKTOP_NAME or capy_windows("Default"):
        raise CdpError("Capy must be on its invisible dedicated desktop. No ordinary window was accessed.")


def app_process_exists():
    result = subprocess.run(["tasklist.exe", "/FI", "IMAGENAME eq Capy.exe", "/FO", "CSV", "/NH"],
                            capture_output=True, text=True, errors="replace", timeout=15,
                            creationflags=subprocess.CREATE_NO_WINDOW, check=True)
    return any(row and row[0].casefold() == "capy.exe" for row in csv.reader(result.stdout.splitlines()))


def verify_connection(owner, port):
    verify_desktop()
    if owner not in {window["pid"] for window in capy_windows(DESKTOP_NAME)} or port not in listeners(owner):
        raise CdpError("The verified Capy desktop or local listener changed.")


def find_connection():
    verify_desktop()
    for owner in {window["pid"] for window in capy_windows(DESKTOP_NAME)}:
        for port in listeners(owner):
            try:
                if get_json(port, "/json/version").get("Protocol-Version"):
                    return Browser(port, owner, verify_connection)
            except (OSError, ValueError, CdpError):
                continue
    return None


def connect_app():
    verify_desktop()
    active = find_connection()
    if active:
        return active
    if capy_windows(DESKTOP_NAME) or app_process_exists():
        raise CdpError("Capy is already running without a verified isolated control listener. Close that instance before starting the bridge.")
    app = executable()
    with socket.socket() as temp:
        temp.bind(("127.0.0.1", 0))
        port = temp.getsockname()[1]
    with IsolatedDesktop() as desk:
        process = desk.launch([app, "--force-renderer-accessibility",
                               "--remote-debugging-address=127.0.0.1", f"--remote-debugging-port={port}"], app.parent)
        try:
            for _ in range(75):
                time.sleep(0.3)
                active = find_connection()
                if active:
                    return active
        finally:
            process.close()
    raise CdpError("The isolated Capy application did not expose its local UI.")
