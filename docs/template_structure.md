# Understanding the Python template

The template script runs in OMERO's script processor and reuses the authenticated session. It lists selected images or all images in selected datasets, avoiding duplicate image IDs.

- **Imports:** OMERO scripting API, BlitzGateway and wrapped types.
- **1. `get_images()`:** Retrieve unique images from the selected images or datasets.
- **2. `process_image()`:** Implement your own processing logic.
- **3a. `scripts.client()`:** Define the script name, description, metadata and input parameters.
- **3b. `getInputs()` and `BlitzGateway()`:** Retrieve input values and reuse the authenticated OMERO session.
- **3c. Image loop:** Apply the processing function to each image.
- **3d. `setOutput()`:** Return results to the OMERO client.
- **`finally`:** Ensure the script session is closed, even if an error occurs.
- **4. Entry point:** Start the script execution.

When developing a new script, the main sections to customize are
`process_image()` and `scripts.client()`. Other sections can be
adapted as needed, while the session cleanup and entry point
should normally remain unchanged.

## Current inputs

| Name | Type | Purpose |
| --- | --- | --- |
| `Data_Type` | String | Choose `Image` (default) or `Dataset`. |
| `IDs` | List of long integers | IDs of selected images or datasets. |

Both parameters are required. When launched from OMERO.web, the current selection can populate these fields. A dataset is expanded into its images and duplicate image IDs are processed only once.

## Inputs, logs and outputs

- `Data_Type` and `IDs` follow the OMERO selection convention. The example supports `Image` and `Dataset` only.
- `scripts.String()` and `scripts.List()` describe inputs that OMERO clients can present to users. The commented `scripts.Bool()` example demonstrates an additional checkbox input.
- `client.getInputs(unwrap=True)` gives the script ordinary Python values; additional inputs can be read via `params.get()`.
- `print()` writes to the execution log, whereas `client.setOutput("Message", rstring(message))` returns a short result message to the client.
- `rlong` and `rstring` are OMERO types used when declaring the list element type and returning a string result.

## Basic options for new scripts

The input form is defined in `scripts.client()`. Add parameters there, before the script metadata (`version`, `authors`, etc.). Typical parameter declarations include:

| Declaration | Purpose |
| --- | --- |
| `scripts.String()` | Text input, or a choice of strings using `values`. |
| `scripts.Bool()` | Checkbox. |
| `scripts.Int()` | Integer input, optionally with `min` and `max`. |
| `scripts.List().ofType(...)` | List of values of a specified OMERO type. |

Use `description` to explain a field, `optional` to make it optional or required, `default` to provide an initial value and `grouping` to control its position in the interface.

For example, the following optional input can be added after `IDs`:

```python
scripts.Bool(
    "Verbose",
    optional=True,
    grouping="3",
    description="Print additional information",
    default=False,
),
```

To make this option do something, add a corresponding condition inside `process_image()`:

```python
if params.get("Verbose", False):
    print(f"Image dimensions: {image.getSizeX()} x {image.getSizeY()}")
```

This is an illustrative extension, not an enabled parameter of the current template.

## Output options

The current script prints image IDs and names to the execution log and returns a `Message` with the number of processed images. In future scripts, OMERO clients can also present links to generated images, downloadable files or URLs when the corresponding OMERO output objects are returned. These are not implemented in the basic template; see the official [script output conventions](https://omero.readthedocs.io/en/stable/developers/scripts/style-guide.html#script-outputs).


For additional guidance, consult the [style guide](https://omero.readthedocs.io/en/stable/developers/scripts/style-guide.html).

The [historical OMERO example-scripts repository](https://github.com/openmicroscopy/omero-example-scripts) is another useful reference for script organization and examples. Its declared compatibility is OMERO 4.4–5.0; review individual examples for Python 3 and OMERO 5.6 compatibility before reuse.
