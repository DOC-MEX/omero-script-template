# OMERO script template

A small starting point for developing, installing and testing OMERO server-side Python scripts. The aim is to make the development workflow accessible to new OMERO script developers, without introducing a new framework.

## Included tools

- `OMERO_script_template.py`: a documented, simple example that lists selected images or images in selected datasets.
- `install_script.sh`: a Bash utility for installing and updating scripts on native Linux and Docker OMERO deployments.

## Requirements

- A working OMERO.server and `omero-py` available in its script processor environment.
- Administrative permission to write into the server's script directory (sudo on native Linux, or Docker access).

## Quick start

From the repository directory:

```bash
chmod +x install_script.sh
```

For Docker installations, set `CONTAINER` in `install_script.sh` to your actual OMERO server container name. Adjust `OMERO_HOME` and `OWNER` in the script if your installation uses a different path or service account.

Install the template in the default `annotation_scripts` directory:

```bash
./install_script.sh --install OMERO_script_template.py
```

Install it in a custom directory (created if it does not exist):

```bash
./install_script.sh --install OMERO_script_template.py --directory example
```

After modifying your local script, update the existing copy in the corresponding directory:

```bash
./install_script.sh --update OMERO_script_template.py
./install_script.sh --update OMERO_script_template.py --directory example
```

## Installation options

| Parameter | Description |
| --- | --- |
| `--install SCRIPT.py` | Install a new script. Refuses to overwrite an existing file. |
| `--update SCRIPT.py` | Replace an existing script with the same filename. |
| `--directory NAME` | Specify the script directory (default: `annotation_scripts`). |

Before installing or updating, the utility displays the OMERO environment, server paths, version (if identifiable from the release directory), source and destination, and asks for confirmation (`[y/N]`). Press Enter or type `n` to cancel.

Updates replace the existing file without creating a backup. Only install scripts you trust, as they execute on the OMERO server.


Documentation and references
- [Understanding the example template](docs/template_structure.md): script structure, basic input parameters and outputs.ß