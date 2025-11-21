# -*- coding: utf-8 -*-
import maya.cmds as cmds
import os
import json
import uuid
import sys
import importlib

# --- Constants ---
WORKSPACE_CONTROL_NAME = "ToolBox_WorkspaceControl"
WINDOW_TITLE = "ToolBox"
CONFIG_FILE_NAME = "toolBox_config.json"

# --- Configuration File Helpers ---

def get_config_path():
    """Gets the absolute path to the configuration JSON file."""
    script_path = os.path.dirname(__file__)
    return os.path.join(script_path, CONFIG_FILE_NAME)

def read_config():
    """Reads the button configurations from the JSON file."""
    config_path = get_config_path()
    if not os.path.exists(config_path):
        return []
    try:
        with open(config_path, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []

def write_config(data):
    """Writes the given data to the button configuration JSON file."""
    config_path = get_config_path()
    with open(config_path, 'w') as f:
        json.dump(data, f, indent=4)

def add_button_to_config(label, script_path, function_name):
    """Adds a new button configuration to the JSON file."""
    config = read_config()
    new_button = {
        "id": str(uuid.uuid4()), # Unique ID for this button
        "label": label,
        "script_path": script_path,
        "function_name": function_name
    }
    config.append(new_button)
    write_config(config)

# --- Main Script Execution Logic ---

def run_external_script(button_id):
    """
    Finds the script by its ID in the config and executes the specified function
    using a robust package-aware import method.
    """
    config = read_config()
    button_data = next((item for item in config if item["id"] == button_id), None)

    if not button_data:
        cmds.warning("ToolBox: Could not find button configuration for ID: %s" % button_id)
        return

    script_path = button_data.get("script_path")
    function_name = button_data.get("function_name")

    if not os.path.exists(script_path):
        cmds.warning("ToolBox: Script file not found: %s" % script_path)
        return

    # Initialize module_name to None for the error case
    module_name = None
    try:
        # --- Final, most robust import logic ---
        
        # The root of our tool is the directory containing this toolBox.py file
        tool_root_dir = os.path.dirname(__file__)
        
        # Ensure the root directory of the tool is in the Python path
        if tool_root_dir not in sys.path:
            sys.path.insert(0, tool_root_dir)

        # Construct a proper module path relative to the tool's root directory
        # e.g., "//.../panelOfScripts/scripts/my_script.py" becomes "scripts.my_script"
        relative_path = os.path.relpath(script_path, tool_root_dir)
        module_path_str = os.path.splitext(relative_path)[0]
        module_name = module_path_str.replace(os.sep, '.')

        print("ToolBox: Attempting to import module as '%s'" % module_name)

        # Instead of reloading, completely remove the module from cache.
        # This forces a fresh import every time and is more reliable than reload().
        if module_name in sys.modules:
            del sys.modules[module_name]

        # Always do a fresh import.
        module = importlib.import_module(module_name)

        # Get the function from the module and execute it
        func = getattr(module, function_name)
        
        print("ToolBox: Executing %s from %s" % (function_name, script_path))
        func()

    except ImportError as e:
        cmds.warning("ToolBox: Failed to import module '%s'. Error: %s" % (module_name, e))
    except AttributeError:
        cmds.warning("ToolBox: Function '%s' not found in script '%s'." % (function_name, script_path))
    except Exception as e:
        cmds.warning("ToolBox: An error occurred: %s" % str(e))


# --- UI Creation ---

def tool_box_manager():
    """Entry function to create or restore the dockable panel."""
    # Using reload for development, can be removed in production
    import toolBox
    reload(toolBox)
    toolBox.create_tool_box_panel()

def create_tool_box_panel():
    """Creates or refreshes the main dockable panel."""
    # If panel exists, just refresh its content and show it.
    if cmds.workspaceControl(WORKSPACE_CONTROL_NAME, query=True, exists=True):
        cmds.workspaceControl(WORKSPACE_CONTROL_NAME, edit=True, restore=True)
        # This is the key fix: rebuild the UI inside the existing control.
        build_ui_content(WORKSPACE_CONTROL_NAME)
        return

    # If it doesn't exist, create it for the first time.
    main_control = cmds.workspaceControl(
        WORKSPACE_CONTROL_NAME,
        initialWidth=300,
        tabToControl=["Outliner", -1],
        label=WINDOW_TITLE
    )
    
    # The uiScript is crucial for Maya to rebuild the UI on restart
    ui_script = 'import toolBox; reload(toolBox); toolBox.build_ui_content("%s")' % main_control
    cmds.workspaceControl(main_control, edit=True, uiScript=ui_script)
    
    build_ui_content(main_control)

def build_ui_content(parent_layout):
    """Builds the dynamic UI content with the '+' button anchored to the bottom."""
    # Clear old UI elements
    if cmds.layout(parent_layout, query=True, childArray=True):
        cmds.deleteUI(cmds.layout(parent_layout, query=True, childArray=True))

    # Use a formLayout to anchor controls
    form = cmds.formLayout(parent=parent_layout)

    # Define controls
    add_button = cmds.button(label="+", height=30, command=lambda *args: show_add_button_window(), parent=form)
    separator = cmds.separator(height=10, style='in', parent=form)
    scroll_layout = cmds.scrollLayout(childResizable=True, parent=form)

    # This column layout will contain the dynamically generated buttons
    button_column = cmds.columnLayout(adjustableColumn=True, rowSpacing=5, parent=scroll_layout)

    # --- Dynamic Buttons ---
    cmds.text(label="--- My Scripts ---", height=25, font="boldLabelFont", parent=button_column)
    
    buttons_config = read_config()
    if not buttons_config:
        cmds.text(label="No scripts configured yet.\nClick '+' to add one.", align="center", parent=button_column)
    else:
        for button_data in buttons_config:
            cmds.button(
                label=button_data["label"],
                height=35,
                command=lambda _, bd=button_data: run_external_script(bd["id"]),
                parent=button_column
            )
    
    # --- Define Attachments for the Form Layout ---
    cmds.formLayout(form, edit=True,
        attachForm=[
            (scroll_layout, 'top', 5),
            (scroll_layout, 'left', 5),
            (scroll_layout, 'right', 5),
            
            (separator, 'left', 0),
            (separator, 'right', 0),
            
            (add_button, 'bottom', 5),
            (add_button, 'left', 5),
            (add_button, 'right', 5)
        ],
        attachControl=[
            (scroll_layout, 'bottom', 5, separator), # Attach bottom of scroll view to top of separator
            (separator, 'bottom', 5, add_button)    # Attach bottom of separator to top of '+' button
        ]
    )

def show_add_button_window():
    """Shows the popup window to add a new button."""
    window_name = "add_button_window"
    if cmds.window(window_name, exists=True):
        cmds.deleteUI(window_name)

    cmds.window(window_name, title="Add New Script Button", widthHeight=(400, 150))
    
    layout = cmds.columnLayout(adjustableColumn=True, rowSpacing=5, parent=window_name)
    
    # UI Fields
    label_field = cmds.textFieldGrp(label="Button Label:", text="", columnWidth=[(1, 100), (2, 280)])
    path_field = cmds.textFieldButtonGrp(
        label="Script Path:", 
        text="", 
        buttonLabel="...", 
        columnWidth=[(1, 100), (2, 220), (3, 50)],
        buttonCommand=lambda: select_script_file(path_field)
    )
    func_field = cmds.textFieldGrp(label="Function Name:", text="", columnWidth=[(1, 100), (2, 280)])
    
    cmds.separator(height=10, style='none')
    
    # Save and Cancel buttons
    cmds.rowLayout(numberOfColumns=2, columnWidth2=(198, 198), parent=layout)
    cmds.button(label="Save", command=lambda *args: save_new_button_logic(window_name, label_field, path_field, func_field))
    cmds.button(label="Cancel", command=lambda *args: cmds.deleteUI(window_name))
    
    cmds.showWindow(window_name)

def select_script_file(path_field):
    """Opens a file dialog to select a Python script."""
    file_path = cmds.fileDialog2(fileFilter="Python Files (*.py)", dialogStyle=2, fileMode=1)
    if file_path and file_path[0]:
        cmds.textFieldButtonGrp(path_field, edit=True, text=file_path[0])

def save_new_button_logic(window_name, label_field, path_field, func_field):
    """Gathers data from the popup, saves it, and refreshes the UI."""
    label = cmds.textFieldGrp(label_field, query=True, text=True)
    script_path = cmds.textFieldButtonGrp(path_field, query=True, text=True)
    function_name = cmds.textFieldGrp(func_field, query=True, text=True)

    # Basic validation
    if not all([label, script_path, function_name]):
        cmds.warning("All fields are required.")
        return

    add_button_to_config(label, script_path, function_name)
    
    cmds.deleteUI(window_name)
    
    # Refresh the main panel to show the new button
    create_tool_box_panel()