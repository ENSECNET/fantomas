"""
Build a single Windows executable with PyInstaller.

    python build/build_exe.py    ->  dist/fantomas.exe

Bundles the FastAPI app + UI; the exe starts the server on loopback and opens
the browser. Pure ASCII; no external runtime required on the target host.

NOTE: skeleton build script.
"""
