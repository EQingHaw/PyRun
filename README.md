
# PyRun v0.1

## Test on Android with Pydroid 3

1. Make sure Kivy support is available.
2. Open `main.py` and run it.
3. Try the starter code, then test Run, Save, New and Open.

## Included
- Python editor
- Run code and display output/errors
- Save and open `.py` files in PyRun's private app folder
- New file

## Limitations
- Not a security sandbox: run only code you trust.
- Code currently executes in-process; an infinite loop can freeze the prototype.
- `input()` is not supported yet.
- No syntax highlighting, multi-file projects, package manager, or converter yet.
- Files are saved in app-private storage, not arbitrary shared folders.

## APK
Build with Buildozer from a Linux/macOS environment. See `buildozer.spec`.


____________________________________________________________________


Feel free to contribute. Any issues, contact me https://t.me/EQHdev. 
