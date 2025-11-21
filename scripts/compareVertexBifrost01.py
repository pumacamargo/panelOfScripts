import dev1.lib.common.scripts.fileOps as lib_fileOps
import maya.cmds as cmds

def get_shape_node(transform_name):
    """Devuelve el primer shape node de un transform."""
    shapes = cmds.listRelatives(transform_name, shapes=True, fullPath=False)
    return shapes[0] if shapes else None

def run_bifrost_comparison():
    """The main logic of the script."""
    selection = cmds.ls(sl=1)
    if len(selection)>1:
        base = selection[0]
        target = selection[1]
        
        baseShape = get_shape_node(base)
        targetShape = get_shape_node(target)

        file_full_path = "//rdfs03/dev1rigging/facial rigging/deliveries/week 2025-11-10/Arturo/bifrostComparingNode01.ma"
        imported_nodes = lib_fileOps.open_maya_file(file_full_path, mode = 'import', namespace = None)[0]
        
        bifrostShape = get_shape_node(imported_nodes)
        
        cmds.connectAttr(baseShape+".outMesh", bifrostShape+".mesh_truth")
        cmds.connectAttr(targetShape+".outMesh", bifrostShape+".mesh_target")
        
    else:
        print("select 2 geometries")

if __name__ == "__main__":
    run_bifrost_comparison()