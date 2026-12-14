import bpy
from .node_editor import STKeditor

class node(bpy.types.Node):
    bl_idname = 'STK_node'
    bl_label = 'STK Node'
    bl_icon = 'INFO'

    s_input: bpy.props.StringProperty(name="input", default="")
    s_output: bpy.props.StringProperty(name="output", default="")

    # check good space editor
    @classmethod
    def poll(cls, node_tree):
        return node_tree.bl_idname == STKeditor.bl_idname

    # initialisation node
    def node_input(self, type_node, name, label, value=None):
        socket = self.inputs.new(type_node, label)
        if value is not None and hasattr(socket, "default_value"):
            socket.default_value = value
        return socket
    
    def del_node_input(self, name):
        if self.inputs.get(name): self.inputs.remove(self.inputs[name])
    
    def node_output(self, type_node, name, label, value=None):
        socket = self.outputs.new(type_node, label)
        if value is not None and hasattr(socket, "default_value"):
            socket.default_value = value
        return socket
    
    def del_node_output(self, name):
        if self.outputs.get(name): self.outputs.remove(self.outputs[name])
    # =========================
    def draw_buttons(self, context, layout):
        pass

    def copy(self, node):
        if self.bl_idname:
            self.label = self.name
        print(f"Copy {self.name} too {node.name}")

    def free(self):  # Delete node
        print(f"remove node {self.name}")
    
    def process(self, context, id, path):
        if len(self.inputs) > 0:
            data_socket = ""
            if self.inputs[0].is_linked:
                data_socket = str(self.inputs[0].links[0].from_socket.default_value)
            return data_socket
    
    def process_group(self, context, id, path):
        pass

    def update_value_node(self, context):
        for output in self.outputs:
            for link in output.links:
                if hasattr(link.to_node, "update"):
                    link.to_node.update()

    def update(self):
        if getattr(self, "_stk_updating", False):
            return
        self._stk_updating = True
        try:
            self.process(bpy.context, None, None)
            self.update_value_node(bpy.context)
        finally:
            self._stk_updating = False