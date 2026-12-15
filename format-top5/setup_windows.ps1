# Einmalige Einrichtung fuer Windows 10 (PowerShell als normaler Benutzer starten).
# NICHT auf Windows getestet: bei einem Fehler die Meldung an Claude schicken.
$ErrorActionPreference = "Stop"
winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements
winget install -e --id Python.Python.3.11 --accept-source-agreements --accept-package-agreements
winget install -e --id Git.Git --accept-source-agreements --accept-package-agreements
# Terminal neu oeffnen, damit PATH aktualisiert ist, dann diesen Teil erneut starten:
python -m pip install --upgrade pip
python -m pip install numpy opencv-python pillow faster-whisper
# Modelle in den Ordner "models" neben dem Skript laden
$m = Join-Path $PSScriptRoot "models"; New-Item -ItemType Directory -Force $m | Out-Null
Invoke-WebRequest "https://huggingface.co/unity/inference-engine-yolo/resolve/main/models/yolov8n.onnx" -OutFile (Join-Path $m "yolov8n.onnx")
Invoke-WebRequest "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx" -OutFile (Join-Path $m "yunet.onnx")
# Schrift Inter ExtraBold/Black von https://rsms.me/inter/ manuell installieren (Rechtsklick -> Installieren)
Write-Host "Fertig. Pruefen: ffmpeg -version ; python -c `"import cv2, numpy, PIL, faster_whisper`""
