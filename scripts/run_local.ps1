$ErrorActionPreference = 'Stop'
$api = Start-Process -FilePath .\.venv\Scripts\python.exe -ArgumentList '-m','uvicorn','bondsentry.api.main:app','--host','127.0.0.1','--port','8000' -PassThru -WindowStyle Hidden
Write-Host "API started with PID $($api.Id). Starting dashboard..."
& .\.venv\Scripts\python.exe -m streamlit run src\bondsentry\dashboard\app.py
