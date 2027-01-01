<#
.SYNOPSIS
Installs, runs and repairs with the PowerShell check tools. The justfile calls this script.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [ValidateSet('Setup', 'Lint', 'Fix', 'Test')]
    [string] $Task
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$root = Split-Path -Path $PSScriptRoot -Parent
$modules = @{ Pester = '6.3.0'; PSScriptAnalyzer = '1.25.0' }
$analysis = @{
    Path     = $root
    Recurse  = $true
    Settings = Join-Path $root 'PSScriptAnalyzerSettings.psd1'
}

if ($Task -eq 'Setup') {
    foreach ($name in $modules.Keys) {
        $wanted = [version] $modules[$name]
        if (Get-Module -Name $name -ListAvailable | Where-Object { $_.Version -eq $wanted }) { continue }
        Write-Output "Installing $name $wanted for the current user"
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        $null = Get-PackageProvider -Name NuGet -ForceBootstrap
        Install-Module -Name $name -RequiredVersion $wanted -Scope CurrentUser -Force -SkipPublisherCheck
    }
    exit 0
}

if ($Task -eq 'Test') {
    Import-Module -Name Pester -RequiredVersion $modules.Pester
    $result = Invoke-Pester -Path (Join-Path $root 'tests') -PassThru
    if ($result.Result -ne 'Passed') { exit 1 }
    exit 0
}

Import-Module -Name PSScriptAnalyzer -RequiredVersion $modules.PSScriptAnalyzer
if ($Task -eq 'Fix') {
    $null = Invoke-ScriptAnalyzer @analysis -Fix
}
$problems = @(Invoke-ScriptAnalyzer @analysis)
$problems | Format-Table -Property Severity, RuleName, ScriptName, Line, Message -Wrap | Out-String | Write-Output
if ($problems.Count -gt 0) { exit 1 }
