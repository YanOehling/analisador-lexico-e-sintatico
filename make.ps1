# Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
# Equivalente local para Windows (PowerShell) do Makefile (uso apenas para testes locais).
# Uso: .\make.ps1 [compilar|executar|lexico|sintatico|limpar] [caminho_arquivo.lcc]

param(
    [string]$Alvo = "compilar",
    [string]$Arq = "codigos_fonte/arvore-binaria-de-busca.lcc",
    [string]$Python = "python"
)

$ErrorActionPreference = "Stop"

$PythonVersao = "3.11.2"
$PyFlags = @("-W", "error")

$Fontes = @(
    "main.py",
    "analise_lexica/afds.py",
    "analise_lexica/lexer.py",
    "analise_lexica/main.py",
    "analise_sintatica/gramatica.py",
    "analise_sintatica/analisador_sintatico.py",
    "analise_sintatica/main.py"
)

switch ($Alvo.ToLower()) {
    "compilar" {
        Write-Host "Compilando modulos (alvo: Python $PythonVersao, executavel: $Python)..."
        & $Python --version
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
        & $Python @PyFlags -m py_compile @Fontes
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
        Write-Host "Compilacao concluida sem erros nem warnings."
        exit 0
    }
    "executar" {
        & $Python @PyFlags main.py $Arq
        exit $LASTEXITCODE
    }
    "lexico" {
        & $Python @PyFlags analise_lexica/main.py $Arq
        exit $LASTEXITCODE
    }
    "sintatico" {
        & $Python @PyFlags analise_sintatica/main.py $Arq
        exit $LASTEXITCODE
    }
    "limpar" {
        foreach ($dir in @("__pycache__", "analise_lexica/__pycache__", "analise_sintatica/__pycache__")) {
            if (Test-Path $dir) {
                Remove-Item -Recurse -Force $dir
            }
        }
        Write-Host "Caches removidos."
        exit 0
    }
    default {
        Write-Host "Alvo desconhecido: $Alvo"
        Write-Host "Uso: .\make.ps1 [compilar|executar|lexico|sintatico|limpar] [caminho_arquivo.lcc]"
        exit 2
    }
}
