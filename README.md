# NoteFolio Builder for TI-89

A simple Python tool to turn text files into `.89y` files that can be read on a TI-89 Titanium.

> [!NOTE]
> This tool is designed to work with a specific template file. It handles all the complicated binary encoding and checksums so you don't have to.

## Background
I wanted a way to send text notes to my TI-89, but the calculator expects a very specific binary format that is hard to create by hand. I wrote this tool to take a standard text file and "wrap" it inside a template file that the calculator can understand. It handles the math and the binary structure for you.

## How to use

The tool has a simple window interface. 

1. **Load the Template:** Click "Browse Template" and select the `.80y` template file provided with the script.
2. **Enter your Note:** Paste the text you want to send into the text box.
3. **Settings:** The "Variable Name" will automatically match your filename. You can change this if you want, but keep it under 8 characters and use lowercase letters.
4. **Generate:** Click the green **GENERATE .89y FILE** button.

The script will create a new file in the same folder as your template.

## Safety and Rules
The script includes a few checks to make sure things don't break:
- **Validation:** It checks the template to make sure it is a valid TI file before doing anything.
- **Size Limit:** The TI-89 has a memory limit. If your note is too large (over 65,000 bytes), the script will show an error instead of creating a broken file.
- **Naming:** The script automatically cleans up the variable names to follow the calculator's rules (lowercase and alphanumeric only).

## Troubleshooting

**The build failed with a "Template Error"**
This usually means the template file was moved or changed. Make sure you are using the original `.89y` template that came with the script.

**The calculator won't show the file**
Make sure you delete any old variables with the same name on your calculator before sending the new one. The calculator can get confused if a variable with that name already exists.

**The text looks weird on the calculator**
The script uses standard ASCII encoding. If you use very special symbols, they might not show up correctly on the TI-89 screen.

## License
Released under the [MIT License](LICENSE).
