# --- SCRIPT UNIFICADO DE REINICIO Y LANZAMIENTO ---
# Este script primero elimina el panel antiguo y luego construye el nuevo.
# Usa este unico script en tu boton del shelf de Maya.

import sys
import os
import maya.cmds as cmds

print("--- Ejecutando Lanzador Unificado de ToolBox ---")

try:
    # --- Parte 1: Reiniciar el UI ---
    # Borra el panel antiguo para asegurar una recarga limpia.
    WORKSPACE_CONTROL_NAME = "ToolBox_WorkspaceControl"
    if cmds.workspaceControl(WORKSPACE_CONTROL_NAME, query=True, exists=True):
        cmds.deleteUI(WORKSPACE_CONTROL_NAME, control=True)
        print("ToolBox: Panel antiguo eliminado para un refresco limpio.")

    # --- Parte 2: Lanzar el Panel ---
    # Define la ruta y carga el toolbox.
    TOOLBOX_DIR = r"\\rdfs01\Dev1CommonTech\100_TA\Rigging\personal\Arturo\dev\panelOfScripts"

    if TOOLBOX_DIR not in sys.path:
        sys.path.append(TOOLBOX_DIR)

    import toolBox
    
    # Para Python 3, se usa: from importlib import reload
    reload(toolBox)
    
    toolBox.tool_box_manager()
    
    print("ToolBox: Panel recargado exitosamente.")

except Exception as e:
    cmds.error("ToolBox: Ocurrio un error durante el lanzamiento unificado: %s" % e)