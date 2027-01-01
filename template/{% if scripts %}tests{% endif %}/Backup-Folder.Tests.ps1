BeforeAll {
    $script:backup = Join-Path $PSScriptRoot '../scripts/Backup-Folder.ps1'
}

Describe 'Backup-Folder' {
    BeforeEach {
        $script:source = Join-Path $TestDrive 'my notes'
        $script:destination = Join-Path $TestDrive 'backups'
        $null = New-Item -Path $source -ItemType Directory -Force
        Set-Content -Path (Join-Path $source 'note.txt') -Value 'hello'
        if (Test-Path $destination) { Remove-Item -Path $destination -Recurse }
    }

    It 'saves the folder with its files' {
        $archive = & $backup -Source $source -Destination $destination
        $archive.Name | Should -Match '^my notes-\d{8}-\d{6}\.zip$'
        $restored = Join-Path $TestDrive 'restored'
        Expand-Archive -LiteralPath $archive.FullName -DestinationPath $restored -Force
        Get-Content -Path (Join-Path $restored 'my notes/note.txt') | Should -Be 'hello'
    }

    It 'changes nothing with -WhatIf' {
        & $backup -Source $source -Destination $destination -WhatIf
        Test-Path $destination | Should -BeFalse
    }

    It 'stops when the source does not exist' {
        { & $backup -Source (Join-Path $TestDrive 'missing') -Destination $destination } | Should -Throw
    }
}
