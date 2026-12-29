# SupplySphere Windows Environment Setup Script
Write-Host "Setting up SupplySphere Python environment..." -ForegroundColor Cyan
python -m pip install --upgrade pip
pip install -r requirements.txt
Write-Host "Next steps:" -ForegroundColor Green
Write-Host "  1. python scripts/download_data.py"
Write-Host "  2. python scripts/run_pipeline.py"
Write-Host "  3. python scripts/generate_tmdl.py"
Write-Host "  4. python scripts/generate_pbir.py"
Write-Host "  5. python scripts/validate_project.py"
Write-Host "  6. Open powerbi/SupplySphere.pbip in Power BI Desktop"
