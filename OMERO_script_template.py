#!/usr/bin/env python3
"""Basic template for developing OMERO server-side scripts.

This example lists selected images or images within selected datasets.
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
    """
    # TODO: Replace the example below with your own functionality.
    # For example: read metadata, create annotations or export data.

    # This example retrieves the image ID and name.
    # print() writes information to the script's standard output log.
    print(f"Image:{image.getId()} - {image.getName()}")


# ---------------------------------------------------------------------
# 3. Define the script interface and execution workflow
# ---------------------------------------------------------------------

def run_script():
    """Declare inputs, execute the script and report results."""

    client = scripts.client(
        # Update the name and description when creating a new script.
        "OMERO_Script_Template.py",
        "List selected images or images in selected datasets.",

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
        # Example of an optional checkbox (uncomment to enable):
        # scripts.Bool(
        #     "Verbose",
        #     optional=True,
        #     grouping="3",
        #     description="Print additional information",
        #     default=False,
        # ),
        # Read its value with params.get("Verbose", False).

        # Script metadata: version, authors, institutions and contact email.
        version="0.1.0",
        authors=["Your name"],
        institutions=["Your institution"],
        contact="Your email address",
    )

    #  Read the parameters and connect to OMERO
    # The try/finally block ensures session cleanup even if an error occurs.
    try:
        # unwrap=True converts OMERO values into ordinary Python values
        # (for example, strings, integers, lists and booleans).
        params = client.getInputs(unwrap=True)

        # Reuse the authenticated session provided by the script processor.
        # No username, password or separate login is needed.
        conn = BlitzGateway(client_obj=client)

        # Check that the selected object type is supported by this script.
        data_type = params["Data_Type"]

        if data_type not in ("Image", "Dataset"):
            raise ValueError(f"Unsupported data type: {data_type}")

        #  Retrieve and process the selected images
        images, missing = get_images(
            conn, data_type, params["IDs"]
        )

        # Apply the same processing function to each unique image.
        # Pass params so process_image() can use any custom input options.
        for image in images:
            process_image(conn, image, params)

        # 3Prepare and return the result (CUSTOMIZE AS NEEDED)
        # This message summarizes the successfully completed execution.
        message = f"Processed {len(images)} image(s)."

        if missing:
            message += f" Could not access {missing} selected object(s)."

        if not images:
            message += " No images found."

        # Write the summary to the script log.
        print(message)

        # Return a short result message to the OMERO client.
        # rstring() converts the Python string into an OMERO string value.
        client.setOutput("Message", rstring(message))

    finally:
        client.closeSession()

if __name__ == "__main__":
    run_script()
