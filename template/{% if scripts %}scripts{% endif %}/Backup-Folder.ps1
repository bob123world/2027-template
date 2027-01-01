<#
.SYNOPSIS
Saves a folder as a zip file with the date and time in its name.

.EXAMPLE
./Backup-Folder.ps1 -Source C:\Notes -Destination D:\Backups -WhatIf
Shows what would happen, without changing anything.
#>
[CmdletBinding(SupportsShouldProcess)]
param(
    # Folder to save
    [Parameter(Mandatory)]
    [ValidateScript({ Test-Path -LiteralPath $_ -PathType Container })]
    [string] $Source,

    # Folder for the zip file. It is created when needed.
    [Parameter(Mandatory)]
    [string] $Destination
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$folder = Get-Item -LiteralPath $Source
$archive = Join-Path $Destination ('{0}-{1:yyyyMMdd-HHmmss}.zip' -f $folder.Name, (Get-Date))

if ($PSCmdlet.ShouldProcess($archive, "Save '$($folder.FullName)'")) {
    $null = New-Item -Path $Destination -ItemType Directory -Force
    Compress-Archive -LiteralPath $folder.FullName -DestinationPath $archive
    Get-Item -LiteralPath $archive
}
