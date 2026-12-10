# Understanding the example template

The template script lists selected images or all images in selected datasets, avoiding duplicate image IDs. It can also print image dimensions in pixels if requested. 

- **1. `get_images()`:** Retrieve unique images from the selected images or datasets.
- **2. `process_image()`:** Implement your own processing logic.
- **3a. `scripts.client()`:** Define the script name, description, metadata and input parameters.
- **3b. `getInputs()` and `BlitzGateway()`:** Retrieve input values and reuse the authenticated OMERO session.
- **3c. Image loop:** Apply the processing function to each image.
- **3d. `setOutput()`:** Return results to the OMERO client.
- **`finally`:** Ensure the script session is closed.
- **4. Entry point:** Start the script.

When developing a new script, the main sections to customize are
`process_image()` and `scripts.client()`.

## Current inputs

| Name | Type | Purpose |
| --- | --- | --- |
| `Data_Type` | String | Choose `Image` (default) or `Dataset`. |
| `IDs` | List of integers | IDs of selected images or datasets. |
| `Show_Dimensions` | Boolean | Print image width and height in pixels (default: `False`). |

`Data_Type` and `IDs` are required. `Show_Dimensions` is optional and appears as an unchecked checkbox by default.

## Inputs, logs and outputs

- `Data_Type` and `IDs` The example supports `Image` and `Dataset` only.
- `scripts.String()`, `scripts.List()` and `scripts.Bool()` declare inputs that OMERO clients can present to users.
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

### Example: an optional Boolean input (`Show_Dimensions`)


#### 1. Declare the input parameter (section 3a)

Inside `scripts.client()`, after `IDs`, the template declares:

```python
scripts.Bool(
    "Show_Dimensions",
    optional=True,
    grouping="3",
    description="Print image dimensions (width and height)",
    default=False,
),
```

`Show_Dimensions` is the name of the variable, `scripts.Bool()` creates a Boolean input represented by a checkbox in OMERO.web. `optional=True` means the input is not required, and `default=False` sets its initial value to unchecked. Declaring the input alone does not print the dimensions.

#### 2. Retrieve and pass the input value (sections 3b and 3c)

When the user launches the script, the input values are read into a Python dictionary:

```python
params = client.getInputs(unwrap=True)
```

With `unwrap=True`, a supplied Boolean value is a normal Python `True` or `False`, rather than an OMERO wrapped value. The dictionary is then passed to the processing function for each selected image:

```python
for image in images:
    process_image(conn, image, params)
```

#### 3. Use the input value (section 2)

Inside `process_image()`, the image ID and name are always printed. The width and height are printed only if the Boolean is true:

```python
print(f"Image:{image.getId()} - {image.getName()}")

if params.get("Show_Dimensions", False):
    print(f"Dimensions: {image.getSizeX()} x {image.getSizeY()}")
```

`params.get("Show_Dimensions", False)` retrieves the selected value and falls back to `False` if the key is absent. `getSizeX()` and `getSizeY()` return the width and height in pixels.


#### Expected output

For an example image with dimensions of 4000 x 3000 pixels:

**Checkbox unchecked (`False`, default):**

```text
Image:40761 - example.JPG
Processed 1 image(s).
```

**Checkbox checked (`True`):**

```text
Image:40761 - example.JPG
Dimensions: 4000 x 3000
Processed 1 image(s).
```

## Output options

The current script prints image IDs and names (and optionally dimensions) to the execution log and returns a `Message` with the number of processed images. In future scripts, OMERO clients can also present links to generated images, downloadable files or URLs when the corresponding OMERO output objects are returned. These are not implemented in the basic template; see the official [script output conventions](https://omero.readthedocs.io/en/stable/developers/scripts/style-guide.html#script-outputs).

For additional guidance, consult the [style guide](https://omero.readthedocs.io/en/stable/developers/scripts/style-guide.html) and the [OMERO.py scripting API](https://omero-py.readthedocs.io/en/stable/omero.scripts.html).
