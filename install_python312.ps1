# Permitir execução (se necessário)
#Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Instala Python 3.12
Write-Host "Instalando Python 3.12..." -ForegroundColor Cyan
winget install Python.Python.3.12 --silent

# Aguarda a instalação
Start-Sleep -Seconds 5

# Configura PATH
$python312Path = "C:\Users\$env:USERNAME\AppData\Local\Programs\Python\Python312"
$python312Scripts = "$python312Path\Scripts"

if (Test-Path $python312Path) {
    $currentPath = [Environment]::GetEnvironmentVariable("Path", "User")
    
    # Remove referências antigas se existirem
    $pathArray = $currentPath -split ';' | Where-Object { 
        $_ -notlike "*Python312*" -and $_ -ne "" 
    }
    
    # Adiciona Python 3.12 no início
    $newPath = "$python312Path;$python312Scripts;" + ($pathArray -join ';')
    [Environment]::SetEnvironmentVariable("Path", $newPath, "User")
    
    Write-Host "✅ Python 3.12 configurado como padrão!" -ForegroundColor Green
    Write-Host "⚠️  Feche e reabra o PowerShell para aplicar as mudanças." -ForegroundColor Yellow
} else {
    Write-Host "❌ Python 3.12 não foi encontrado no caminho esperado." -ForegroundColor Red
}

Get-Command python

Get-Command py

py --list-paths