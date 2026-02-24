# JSON Generator

A small desktop application written in Python with a Tkinter GUI that allows you to define a dynamic schema and generate JSON data accordingly. The tool is open source and designed to make it easy to build JSON structures on the fly and export them for use in games, tools, or any project that needs quick JSON output.

![App Layout](images/tool_layout.png)
*Quick preview of the tool layout.*

## Features

- Import a JSON schema from a `.json` or `.txt` file.
- Export the current schema to a JSON file.
- Add items according to the defined schema (each item is a JSON object built from the schema properties).
- Preview the generated list of items as a formatted JSON string.
- Copy the generated JSON string to the clipboard with one click.
- Save/export the generated JSON string to a `.json` file.

## Getting Started

### Requirements

- Python 3.10 or later
- `tkinter` (usually included with standard Python installations)

### Running the Application

1. Clone or download this repository:
   ```bash
   git clone <repo-url>
   cd JSONGenerator
   ```
2. (Optional) Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate      # on Windows
   source .venv/bin/activate       # on macOS/Linux
   ```
3. Install any dependencies (if you add any in the future):
   ```bash
   pip install -r requirements.txt
   ```
4. Launch the application:
   ```bash
   python main.py
   ```

### Building an Executable

To bundle the application into a single executable file, [PyInstaller](https://www.pyinstaller.org/) is used.

1. Install PyInstaller in your environment:
   ```bash
   pip install pyinstaller
   ```
2. Run the build command from the project root:
   ```bash
   pyinstaller --onefile main.py
   ```
3. The resulting executable will be located in the `dist` directory (or `build` when using certain flags).

On Windows, you'll find `main.exe` which you can distribute or place alongside any required resources.

## Usage

1. Define a schema by adding property names and optional default values.
2. Add new items using the schema—each item will appear in the left panel.
3. Edit the item values; the JSON preview updates automatically.
4. Use the `Copy to Clipboard` or `Save JSON` buttons to export your data.
5. Schemas can be imported and exported for reuse.

> **Note:** for a quick visual overview, refer to the screenshot above.

## Open Source

This project is completely open source. Feel free to fork, contribute, or adapt the code to your needs. If you modify or enhance the tool, consider submitting a pull request or sharing your changes.

## License

Distributed under the MIT License. See `LICENSE` for more information.
