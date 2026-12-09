#!/usr/bin/env bash
set -euo pipefail

OMERO_HOME="/opt/omero/server/OMERO.server"
CONTAINER="<your_docker_container_name>"  # Replace with your actual Docker container name
OWNER="omero-server:omero-server"
DIRECTORY="annotation_scripts" # Default directory for annotation scripts

usage() {
    echo "Usage: $0 (--install SCRIPT.py | --update SCRIPT.py) [--directory NAME]"
}

if [[ $# -eq 1 && ( "$1" == "--help" || "$1" == "-h" ) ]]; then
    usage
    exit 0
fi
if [[ $# -lt 2 || ( "$1" != "--install" && "$1" != "--update" ) ]]; then
    usage >&2
    exit 1
fi

OPERATION="${1#--}"
SCRIPT_FILE="$2"
shift 2

while [[ $# -gt 0 ]]; do
    case "$1" in
        --directory)
            if [[ $# -lt 2 ]]; then
                usage >&2
                exit 1
            fi
            DIRECTORY="$2"
            shift 2
            ;;
        *)
            usage >&2
            exit 1
            ;;
    esac
done

# Validate the input file and directory name.
if [[ ! -f "$SCRIPT_FILE" || ! -r "$SCRIPT_FILE" || "$SCRIPT_FILE" != *.py ]]; then
    echo "ERROR: Readable Python script required: $SCRIPT_FILE" >&2
    exit 1
fi
if [[ ! "$DIRECTORY" =~ ^[a-zA-Z0-9_-]+$ ]]; then
    echo "ERROR: Invalid directory name: $DIRECTORY" >&2
    exit 1
fi

SCRIPT_FILE="$(cd "$(dirname -- "$SCRIPT_FILE")" && pwd)/$(basename -- "$SCRIPT_FILE")"
BASE_DIR="$OMERO_HOME/lib/scripts/omero"

# Detect native or Docker OMERO installation.
if [[ -d "$BASE_DIR" ]]; then
    echo "Detected native OMERO installation."
    MODE="native"
elif command -v docker >/dev/null 2>&1 &&
     docker exec -u root "$CONTAINER" test -d "$BASE_DIR" 2>/dev/null; then
    echo "Detected Docker OMERO installation: $CONTAINER"
    MODE="docker"
else
    echo "ERROR: No supported OMERO installation found." >&2
    exit 1
fi

# Run commands in the detected server environment.
server() {
    if [[ "$MODE" == "native" ]]; then
        sudo "$@"
    else
        docker exec -u root "$CONTAINER" "$@"
    fi
}

# Resolve the server path and identify the version if it is in the release name.
RESOLVED_HOME="$(server readlink -f -- "$OMERO_HOME")"
VERSION="Unknown"
if [[ "${RESOLVED_HOME##*/}" =~ ^OMERO\.server-([0-9]+\.[0-9]+[^/]*)$ ]]; then
    VERSION="${BASH_REMATCH[1]}"
fi
BASE_DIR="$RESOLVED_HOME/lib/scripts/omero"
SCRIPT_DIR="$BASE_DIR/$DIRECTORY"
TARGET="$SCRIPT_DIR/$(basename -- "$SCRIPT_FILE")"

# Install must not overwrite
check_target() {
    if server test -L "$SCRIPT_DIR" || server test -L "$TARGET"; then
        echo "ERROR: Refusing a symbolic-link destination." >&2
        exit 1
    fi
    if server test -e "$SCRIPT_DIR" && ! server test -d "$SCRIPT_DIR"; then
        echo "ERROR: Category is not a directory: $SCRIPT_DIR" >&2
        exit 1
    fi
    if [[ "$OPERATION" == "install" ]]; then
        if server test -e "$TARGET"; then
            echo "ERROR: Script already exists: $TARGET (use --update)" >&2
            exit 1
        fi
    elif ! server test -f "$TARGET"; then
        echo "ERROR: Existing script not found: $TARGET (use --install)" >&2
        exit 1
    fi
}
check_target

# Display the planned operation before making any changes.
printf '\n%-22s %s\n' \
    "Operation:" "$OPERATION" \
    "OMERO.server version:" "$VERSION" \
    "OMERO home:" "$OMERO_HOME" \
    "Resolved home:" "$RESOLVED_HOME" \
    "Scripts root:" "$BASE_DIR" \
    "Category:" "$DIRECTORY" \
    "Source:" "$SCRIPT_FILE" \
    "Destination:" "$TARGET" \
    "Owner:" "$OWNER" \
    "Permissions:" "0644"

if ! server test -d "$SCRIPT_DIR"; then
    echo "Category action:       Create new directory"
fi
if [[ "$OPERATION" == "update" ]]; then
    echo "WARNING: The existing script will be replaced without a backup."
fi
printf '\nOnly install scripts you trust: they execute on the OMERO server.\n'
printf 'Proceed with %s? [y/N] ' "$OPERATION"
if ! IFS= read -r answer; then
    answer=""
fi
case "$answer" in
    y|Y|yes|Yes|YES) ;;
    *) echo "Cancelled. No files changed."; exit 0 ;;
esac

# Recheck the destination after confirmation.
check_target
if ! server test -d "$SCRIPT_DIR"; then
    server install -d -o "${OWNER%:*}" -g "${OWNER#*:}" -m 755 "$SCRIPT_DIR"
fi

# Install or replace the script with the expected ownership and permissions.
if [[ "$MODE" == "native" ]]; then
    server install -o "${OWNER%:*}" -g "${OWNER#*:}" -m 644 "$SCRIPT_FILE" "$TARGET"
else
    docker cp "$SCRIPT_FILE" "$CONTAINER:$TARGET"
    server chown "$OWNER" "$TARGET"
    server chmod 644 "$TARGET"
fi

if [[ "$OPERATION" == "install" ]]; then
    echo "Installed: $TARGET"
else
    echo "Updated: $TARGET"
fi
