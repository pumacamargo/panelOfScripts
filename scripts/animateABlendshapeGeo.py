import maya.cmds as cmds

def setup_blendshape_and_animation():
    # Get the current selection
    sl = cmds.ls(selection=True, type='transform')

    # 1. Confirm only 1 geometry is selected
    if len(sl) != 1:
        cmds.warning("Please select **exactly one object** (the blendshape target geometry).")
        return
        
    # The selected object
    targetGeo = sl[0]
    neutralGeoName = "scan_01_Neutral"
    
    # 2. Verify the neutral geometry exists
    if cmds.objExists(neutralGeoName):
        
        # 3. Duplicate the neutral geometry twice
        
        # Duplicate 1: Connection Geometry
        conGeo = cmds.duplicate(neutralGeoName, name="connection")[0]
        cmds.parent(conGeo, world=True)
        
        # Duplicate 2: Animation Geometry
        animGeo = cmds.duplicate(neutralGeoName, name="animation")[0]
        cmds.parent(animGeo, world=True)
        
        # Delete history on the duplicates for a clean setup
        cmds.delete(conGeo, constructionHistory=True)
        cmds.delete(animGeo, constructionHistory=True)

        ### --- New: Placement and Visibility --- ###
        
        # Move 'connection' to Translate X 15 and hide it
        cmds.setAttr(conGeo + ".tx", 15)
        cmds.setAttr(conGeo + ".visibility", 0) # Hide the geometry
        
        # Move 'animation' to Translate X 30
        cmds.setAttr(animGeo + ".tx", 30)

        ### --- Part 1: Blendshape (targetGeo -> connection) --- ###
        
        # 4. Apply the selected geometry as a blendshape to 'connection'
        bsNode_conn = cmds.blendShape(targetGeo, conGeo, name="bs_connection_setup")[0]
        
        # 5. Activate the blendshape (weight to 1)
        # This keeps 'connection' deformed by the selected targetGeo
        cmds.setAttr(bsNode_conn + "." + targetGeo, 1.0)
        
        ### --- Part 2: Blendshape and Animation (connection -> animation) --- ###
        
        # 6. Apply the 'connection' geometry as a blendshape to 'animation'
        bsNode_anim = cmds.blendShape(conGeo, animGeo, name="bs_animation_setup")[0]
        
        # 7. Animation of the blendshape ('connection' on 'animation')
        
        targetAttr = bsNode_anim + "." + conGeo 
        
        # Frame 0: Blendshape to 0 (off)
        cmds.setKeyframe(targetAttr, time=0, value=0)
        
        # Frame 20: Blendshape to 1 (on)
        cmds.setKeyframe(targetAttr, time=20, value=1)
        
        # Optional: Set the playback range to view the animation
        cmds.playbackOptions(minTime=0, maxTime=25)
        
        cmds.select(animGeo)
        cmds.inViewMessage(message='Script Completed: **connection** (TX 15, Hidden) and **animation** (TX 30, Animated) geometries created.', fade=True)
        
    else:
        cmds.warning("The neutral geometry **'scan_01_Neutral'** does not exist in the scene.")

# This guard prevents the script from running on import
if __name__ == "__main__":
    setup_blendshape_and_animation()
