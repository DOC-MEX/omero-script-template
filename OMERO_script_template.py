#!/usr/bin/env python3
"""Basic template for developing OMERO server-side scripts.

This example lists selected images or images within selected datasets.
Optionally, it also prints image dimensions in pixels.
It is read-only and does not modify any data in OMERO.

To develop a new script:
    1. Update the script name, description and author information.
    2. Add or modify the input parameters in run_script().
    3. Replace the example logic in process_image().

Requirements: omero-py (available in the OMERO script environment).
"""

# OMERO scripting API: declares inputs and returns script results.
import omero.scripts as scripts
from omero.gateway import BlitzGateway

# OMERO-specific types used when declaring parameters and returning outputs.
from omero.rtypes import rlong, rstring


# ---------------------------------------------------------------------
# 1. Retrieve the selected OMERO objects
# ---------------------------------------------------------------------

def get_images(conn, data_type, ids):
    """Resolve selected images or datasets into a list of unique images.

    conn:      Active OMERO connection (BlitzGateway).
    data_type: Type of selected objects (Image or Dataset).
    ids:       List of selected OMERO object IDs.

    Returns a list of images and the number of unavailable selected objects.
    """
    # Use image IDs as dictionary keys to avoid processing duplicates.
    images = {}
    missing = 0

    for object_id in ids:
        # Retrieve the object using its type and ID.
        obj = conn.getObject(data_type, object_id)

        # An object may not exist or may not be accessible to the user.
        # Report unavailable objects and continue with the remaining ones.
        if obj is None:
            print(f"WARNING: Cannot access {data_type}:{object_id}")
            missing += 1
            continue

        # For an Image, use the object itself.
        # For a Dataset, retrieve the images it contains.
        children = [obj] if data_type == "Image" else obj.listChildren()

        for image in children:
            images[image.getId()] = image

    return list(images.values()), missing


# ---------------------------------------------------------------------
# 2. Implement your own processing logic (CUSTOMIZE THIS SECTION)
# ---------------------------------------------------------------------

def process_image(conn, image, params):
    """Process one image.

    conn:   Active OMERO connection
    image:  OMERO image wrapper
    params: Dictionary ofinput parameters.
    """
    # TODO: Replace the example below with your own functionality.
    # For example: read metadata, create annotations or export data.

    # This simple example retrieves the image ID and name.
    # print() writes information to the script's standard output log.
    print(f"Image:{image.getId()} - {image.getName()}")

    # Example of using an optional Boolean input parameter.
    # Print dimensions in pixels only when the checkbox is checked.
    # If the parameter is absent, params.get() returns False.
    if params.get("Show_Dimensions", False):
        print(f"Dimensions: {image.getSizeX()} x {image.getSizeY()}")


# ---------------------------------------------------------------------
# 3. Define the script interface and execution workflow
# ---------------------------------------------------------------------

def run_script():
    """Declare inputs, execute the script and report results."""

    # 3a. Script registration and input parameters (CUSTOMIZE)
    client = scripts.client(
        # Update the name and description when creating a new script.
        "OMERO_Script_Template.py",
        "List selected images or images in selected datasets, with optional dimensions.",

        # Data_Type and IDs follow the standard OMERO selection convention.
        # OMERO.web can populate them from the user's current selection.
        scripts.String(
            "Data_Type",
            optional=False,  # This parameter is required.
            grouping="1",  # Controls the ordering/grouping in the form.
            description="Type of selected objects",
            values=[rstring("Image"), rstring("Dataset")],
            default="Image",
        ),

        # List of selected image or dataset IDs.
        # ofType(rlong(0)) declares that the list contains long integers.
        scripts.List(
            "IDs",
            optional=False,
            grouping="2",
            description="Selected image or dataset IDs",
        ).ofType(rlong(0)),

        # TODO: Add script-specific input parameters here.

        # Example of an optional Boolean parameter (checkbox in OMERO.web).
        # When checked, process_image() also prints the image width and height.
        scripts.Bool(
            "Show_Dimensions",
            optional=True,
            grouping="3",
            description="Print image dimensions (width and height)",
            default=False,
        ),

        # Script metadata: update these values for your own script.
        version="0.1.0",
        authors=["Your name"],
        institutions=["Your institution"],
        contact="Your email address",
    )

    # 3b. Read the parameters and connect to OMERO
    try:
        # unwrap=True converts OMERO values into Python values
        # (for example, strings, integers, lists and booleans).
        params = client.getInputs(unwrap=True)

        # Reuse the authenticated session
        conn = BlitzGateway(client_obj=client)

        # Check that the selected object  is supported
        data_type = params["Data_Type"]

        if data_type not in ("Image", "Dataset"):
            raise ValueError(f"Unsupported data type: {data_type}")

        # 3c. Retrieve selected images
        images, missing = get_images(
            conn, data_type, params["IDs"]
        )

        # Apply the same processing function to each unique image.
        for image in images:
            process_image(conn, image, params)

        # 3d. Prepare and return the result (CUSTOMIZE AS NEEDED)
        message = f"Processed {len(images)} image(s)."

        if missing:
            message += f" Could not access {missing} selected object(s)."

        if not images:
            message += " No images found."

        print(message)

        # Return a short result message to the OMERO client.
        # OMERO.web displays this in the Activities panel.
        # rstring() converts the Python string into an OMERO string value.
        client.setOutput("Message", rstring(message))

    finally:
        client.closeSession()

if __name__ == "__main__":
    run_script()
