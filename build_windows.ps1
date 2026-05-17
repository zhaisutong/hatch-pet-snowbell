$ErrorActionPreference = "Stop"

python -m pip install -r requirements.txt
python -m pip install pyinstaller

python -m PyInstaller `
  --noconfirm `
  --windowed `
  --onedir `
  --name Snowbell `
  --clean `
  --exclude-module PIL `
  --exclude-module matplotlib `
  --exclude-module numpy `
  --exclude-module pandas `
  --add-data "pet_request.json;." `
  --add-data "final;final" `
  snowbell_app.py

Write-Host "Build complete: dist\Snowbell\Snowbell.exe"
