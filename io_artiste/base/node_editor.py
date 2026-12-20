import bpy

# Editor Node
class STKeditor(bpy.types.NodeTree):
    bl_idname = "STK_editor"
    bl_label = "STK Run Test"
    bl_icon = "AUTO"

    # update data all node in editor
    def update_node_value(self):
        nodes = list(self.nodes)
        processed = set()
        for _ in range(len(nodes)):
            progressed = False
            for node in nodes:
                if node.name in processed:
                    continue
                ready = True
                for input in node.inputs:
                    if input.is_linked and input.links:
                        source = input.links[0].from_node
                        if source.name not in processed:
                            ready = False
                            break
                if ready:
                    try:
                        node.process(bpy.context, None, None)
                    except Exception as e:
                        print(f"[STKeditor] update failed on {node.name}: {e}")
                    processed.add(node.name)
                    progressed = True
            if not progressed:
                for node in nodes:
                    if node.name not in processed:
                        try:
                            node.process(bpy.context, None, None)
                        except Exception as e:
                            print(f"[STKeditor] update failed on {node.name}: {e}")
                break

        for area in bpy.context.screen.areas:
            if area.type == 'NODE_EDITOR':
                for space in area.spaces:
                    if space.type == 'NODE_EDITOR' and space.tree_type == self.bl_idname:
                        area.tag_redraw()

    def update(self):
        self.update_node_value()

    def update_scene_handler(self, scene):
        for area in bpy.context.screen.areas:
            if area.type == 'NODE_EDITOR':
                for space in area.spaces:
                    if space.type == 'NODE_EDITOR':
                        tree = getattr(space, "node_tree", None) or getattr(space, "edit_tree", None)
                        if tree and getattr(tree, "bl_idname", "") == STKeditor.bl_idname:
                            try: tree.update()
                            except Exception: pass