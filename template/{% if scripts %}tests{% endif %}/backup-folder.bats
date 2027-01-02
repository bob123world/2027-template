#!/usr/bin/env bats

setup() {
    backup="$BATS_TEST_DIRNAME/../scripts/backup-folder.sh"
    source_folder="$BATS_TEST_TMPDIR/my notes"
    destination="$BATS_TEST_TMPDIR/backups"
    mkdir -p "$source_folder"
    echo hello >"$source_folder/note.txt"
}

@test "saves the folder with its files" {
    run bash "$backup" "$source_folder" "$destination"
    [ "$status" -eq 0 ]
    [ -f "$output" ]
    tar -xzf "$output" -C "$BATS_TEST_TMPDIR" --one-top-level=restored
    [ "$(cat "$BATS_TEST_TMPDIR/restored/my notes/note.txt")" = "hello" ]
}

@test "changes nothing with --dry-run" {
    run bash "$backup" --dry-run "$source_folder" "$destination"
    [ "$status" -eq 0 ]
    [ ! -e "$destination" ]
}

@test "stops when the source does not exist" {
    run bash "$backup" "$BATS_TEST_TMPDIR/missing" "$destination"
    [ "$status" -eq 1 ]
}
