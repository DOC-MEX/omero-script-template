#!/usr/bin/env bash
set -euo pipefail

OMERO_HOME="/opt/omero/server/OMERO.server"
CONTAINER="<your_docker_container_name>"  # Replace with your actual Docker container name
OWNER="omero-server:omero-server"
DIRECTORY="annotation_scripts" #default directory for annotation scriptsß

usage() {
    echo "Usage: $0 --install SCRIPT.py [--directory DIRECTORY]"
}

if [[ $# -eq 1 && ( "$1" == "--help" || "$1" == "-h" ) ]]; then
    usage
    exit 0
fi

if [[ $# -lt 2 || "$1" != "--install" ]]; then
    usage >&2
    exit 1
fi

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

# Validate the input file
if [[ ! -f "$SCRIPT_FILE" || "$SCRIPT_FILE" != *.py ]]; then
    echo "ERROR: Python script not found: $SCRIPT_FILE" >&2
    exit 1
fi

# Validate the directory name
if [[ ! "$DIRECTORY" =~ ^[a-zA-Z0-9_-]+$ ]]; then
    echo "ERROR: Invalid directory name: $DIRECTORY" >&2
    exit 1
fi

SCRIPT_FILE="$(cd "$(dirname -- "$SCRIPT_FILE")" && pwd)/$(basename -- "$SCRIPT_FILE")"
BASE_DIR="$OMERO_HOME/lib/scripts/omero"
SCRIPT_DIR="$BASE_DIR/$DIRECTORY"
TARGET="$SCRIPT_DIR/$(basename -- "$SCRIPT_FILE")"

# Native OMERO installation
if [[ -d "$BASE_DIR" ]]; then

    echo "Detected native OMERO installation."

    if sudo test -e "$TARGET" || sudo test -L "$TARGET"; then
        echo "ERROR: Script already exists: $TARGET" >&2
        exit 1
    fi

    if ! sudo test -d "$SCRIPT_DIR"; then
        sudo install -d \
            -o "${OWNER%:*}" -g "${OWNER#*:}" \
            -m 755 "$SCRIPT_DIR"
    fi

    sudo install \
        -o "${OWNER%:*}" -g "${OWNER#*:}" \
        -m 644 "$SCRIPT_FILE" "$TARGET"

# Docker OMERO installation
elif command -v docker >/dev/null 2>&1 &&
     docker exec "$CONTAINER" test -d "$BASE_DIR" 2>/dev/null; then

    echo "Detected Docker OMERO installation: $CONTAINER"

    if docker exec -u root "$CONTAINER" test -e "$TARGET" ||
       docker exec -u root "$CONTAINER" test -L "$TARGET"; then
        echo "ERROR: Script already exists: $TARGET" >&2
        exit 1
    fi

    if ! docker exec -u root "$CONTAINER" test -d "$SCRIPT_DIR"; then
        docker exec -u root "$CONTAINER" install -d \
            -o "${OWNER%:*}" -g "${OWNER#*:}" \
            -m 755 "$SCRIPT_DIR"
    fi

    docker cp "$SCRIPT_FILE" "$CONTAINER:$TARGET"

    docker exec -u root "$CONTAINER" chown "$OWNER" "$TARGET"
    docker exec -u root "$CONTAINER" chmod 644 "$TARGET"

else
    echo "ERROR: No supported OMERO installation found." >&2
    exit 1
fi

echo "Installed: $TARGET"