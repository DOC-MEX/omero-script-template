# OMERO script template

A small starting point for developing, installing and testing OMERO server-side Python scripts. The aim is to make the development workflow accessible to new OMERO script developers, without introducing a new framework.

## Included tools

- `OMERO_script_template.py`: a documented, simple example that lists selected images or images in selected datasets.
- `install_script.sh`: a Bash utility for installing and updating scripts on native Linux and Docker OMERO deployments.

## Requirements

- A working OMERO.server  and `omero-py` available in its script processor environment.
- Administrative permission to write into the server's script directory (sudo on native Linux, or Docker access).



## Quick start

From the repository directoryß

```bash
chmod +x install_script.sh
./install_script.sh --install OMERO_script_template.py 
./install_script.sh --install OMERO_script_template.py --directory <new_customize_folder>
```
