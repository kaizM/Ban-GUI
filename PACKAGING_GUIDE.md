# Packaging Guide - Create Standalone .exe

This guide shows how to package the surveillance system into a standalone Windows executable that doesn't require Python installation.

## Method 1: PyInstaller (Recommended)

### Step 1: Install PyInstaller
```bash
pip install pyinstaller
```

### Step 2: Create the Executable
Run this command in the project folder:
```bash
pyinstaller --onefile --windowed --name "SurveillanceSystem" --icon=camera.ico surveillance_gui.py
```

Options explained:
- `--onefile`: Creates single .exe file
- `--windowed`: No console window (GUI only)
- `--name`: Name of the executable
- `--icon`: Custom icon (optional, create camera.ico first)

### Step 3: Find Your Executable
- The .exe will be in the `dist` folder
- Copy `config.py` and any other config files to the same folder

### Step 4: Distribution Package
Create a folder with:
```
SurveillanceSystem/
├── SurveillanceSystem.exe
├── config.py
├── INSTALL_WINDOWS.md
└── README.md
```

Zip this folder and share with users!

---

## Method 2: cx_Freeze (Alternative)

### Install cx_Freeze
```bash
pip install cx_freeze
```

### Create setup.py
```python
from cx_Freeze import setup, Executable

setup(
    name="SurveillanceSystem",
    version="1.0",
    description="Texas License Plate & Face Detection",
    executables=[Executable("surveillance_gui.py", base="Win32GUI")]
)
```

### Build
```bash
python setup.py build
```

---

## Method 3: Auto-Py-to-Exe (Easiest - GUI Based)

### Step 1: Install
```bash
pip install auto-py-to-exe
```

### Step 2: Launch GUI
```bash
auto-py-to-exe
```

### Step 3: Configure
1. Select `surveillance_gui.py` as script
2. Choose "One File"
3. Choose "Window Based" (no console)
4. Add `config.py` in "Additional Files"
5. Click "Convert .py to .exe"

---

## Including AI Models

The AI models (InsightFace buffalo_l) are downloaded on first run. To include them:

### Option A: Pre-download Models
1. Run the app once to download models
2. Copy `.insightface` folder from user home directory
3. Include in distribution package

### Option B: Let Users Download
- Models auto-download on first run (requires internet)
- Takes 10-15 seconds first time only

---

## Complete Distribution Package Structure

```
SurveillanceSystem_v1.0/
├── SurveillanceSystem.exe          # Main executable
├── config.py                        # Camera configuration
├── INSTALL_WINDOWS.md              # User guide
├── README.md                        # Technical docs
├── models/                          # Optional: pre-downloaded AI models
│   └── .insightface/
└── examples/
    └── config_example.py           # Example configuration
```

---

## Testing Your Package

1. **Test on clean Windows machine** (without Python installed)
2. **Verify all features work:**
   - GUI launches correctly
   - Can edit config.py
   - AI models download/load
   - Database creates successfully
   - Detections work properly

---

## Installer Creation (Advanced)

### Using Inno Setup (Professional Installer)

1. Download [Inno Setup](https://jrsoftware.org/isinfo.php)
2. Create installer script:

```inno
[Setup]
AppName=Surveillance System
AppVersion=1.0
DefaultDirName={pf}\SurveillanceSystem
OutputDir=installer
OutputBaseFilename=SurveillanceSystemSetup

[Files]
Source: "dist\SurveillanceSystem.exe"; DestDir: "{app}"
Source: "config.py"; DestDir: "{app}"
Source: "*.md"; DestDir: "{app}"

[Icons]
Name: "{commondesktop}\Surveillance System"; Filename: "{app}\SurveillanceSystem.exe"
```

3. Compile to create `SurveillanceSystemSetup.exe`

---

## File Size Optimization

To reduce .exe size:

```bash
# Use UPX compression
pyinstaller --onefile --windowed --upx-dir=/path/to/upx surveillance_gui.py

# Exclude unnecessary packages
pyinstaller --onefile --windowed --exclude-module matplotlib surveillance_gui.py
```

Expected sizes:
- Without compression: ~500-800 MB (includes all AI libraries)
- With UPX compression: ~300-500 MB
- Installer: ~250-400 MB

---

## Security & Code Signing (Optional)

For professional distribution:

1. **Get Code Signing Certificate** (from DigiCert, Sectigo, etc.)
2. **Sign the executable:**
   ```bash
   signtool sign /f certificate.pfx /p password /t http://timestamp.digicert.com SurveillanceSystem.exe
   ```

This prevents Windows SmartScreen warnings.

---

## Quick Deployment Checklist

✅ Package with PyInstaller  
✅ Include config.py template  
✅ Add INSTALL_WINDOWS.md guide  
✅ Test on clean Windows machine  
✅ Create desktop shortcut in installer  
✅ Sign executable (optional)  
✅ Create installer with Inno Setup (optional)  
✅ Compress final package (ZIP or installer)

---

## Troubleshooting Packaged .exe

### "Failed to execute script" error
- Some antivirus may block: Add exception
- Missing DLLs: Include with `--add-data`

### Models not loading
- Ensure internet connection for first run
- Or pre-package models in distribution

### GUI not appearing
- Make sure `--windowed` flag is used
- Check for Python errors in event viewer

---

## User Installation Steps (Final Package)

**For users receiving your packaged app:**

1. Download and unzip `SurveillanceSystem.zip`
2. Edit `config.py` with camera RTSP URLs
3. Double-click `SurveillanceSystem.exe`
4. Click START to begin surveillance

**No Python required! No dependencies to install!** 🎉
