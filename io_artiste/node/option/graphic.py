import bpy

from ...base.node_base import node


class STK_graphic(node):
    bl_idname = 'STK_graphic'
    bl_label = 'Graphic'
    bl_icon = 'NONE'

    chosen_graphic: bpy.props.EnumProperty(
        name="Graphic",
        description="Select a graphic mode",
        items=[
            ("preset", "Preset", "", "", 0),
            ("custom", "Custom", "", "", 1),
        ],
        default="preset",
        update=lambda self, context: self.update()
    )

    # preset graphic
    gfx_preset: bpy.props.IntProperty(
        name="GFX",
        description="Select a preset graphic mode",
        default=1,
        min=1,
        max=7,
        update=lambda self, context: self.update()
    )
    # custom graphic
    shadow: bpy.props.EnumProperty(
        name="Shadow",
        description="Select a shadow quality",
        items=[
            ("none", "None", "No shadows", "", 0),
            ("low", "Low", "512", "", 1),
            ("medium", "Medium", "1024", "", 2),
            ("high", "High", "2048", "", 3),
            ("ultra", "Ultra", "Soft Shadows", "", 4),
        ],
        default="none",
        update=lambda self, context: self.update()
    )
    lod: bpy.props.EnumProperty(
        name="LOD",
        description="Level of Detail",
        items=[
            ("very low", "Very Low", "", "", 0),
            ("low", "Low", "", "", 1),
            ("medium", "Medium", "", "", 2),
            ("high", "High", "", "", 3),
            ("very high", "Very High", "", "", 4),
            ("ultra high", "Ultra High", "", "", 5)
        ],
        default="very low",
        update=lambda self, context: self.update()
    )
    glow: bpy.props.BoolProperty(name="Glow", description="Enable glow effect", default=False, update=lambda self, context: self.update())
    bloom: bpy.props.BoolProperty(name="Bloom", description="Enable bloom effect", default=False, update=lambda self, context: self.update())
    light_shafts: bpy.props.BoolProperty(name="Light Shafts", description="Enable light shafts (God rays)", default=False, update=lambda self, context: self.update())
    dof: bpy.props.BoolProperty(name="Depth of Field", description="Enable depth of field", default=False, update=lambda self, context: self.update())
    speed_streaks: bpy.props.BoolProperty(name="Speed Streaks", description="Enable speed streaks", default=False, update=lambda self, context: self.update())
    particles: bpy.props.BoolProperty(name="Particles", description="Enable particles", default=False, update=lambda self, context: self.update())
    motion_blur: bpy.props.BoolProperty(name="Motion Blur", description="Enable motion blur", default=False, update=lambda self, context: self.update())
    mlaa: bpy.props.BoolProperty(name="MLAA", description="Enable anti-aliasing", default=False, update=lambda self, context: self.update())
    ssao: bpy.props.BoolProperty(name="SSAO", description="Enable screen space ambient occlusion", default=False, update=lambda self, context: self.update())
    ibl: bpy.props.BoolProperty(name="IBL", description="Enable image based lighting", default=False, update=lambda self, context: self.update())
    hd_textures: bpy.props.BoolProperty(name="HD Textures", description="Enable high definition textures", default=False, update=lambda self, context: self.update())
    ssr: bpy.props.BoolProperty(name="SSR", description="Enable screen space reflections", default=False, update=lambda self, context: self.update())
    dynamic_lights: bpy.props.BoolProperty(name="Dynamic Lights", description="Enable advanced pipeline", default=False, update=lambda self, context: self.update())
    animation_kart: bpy.props.BoolProperty(name="Anim Characters", description="Enable animated characters", default=False, update=lambda self, context: self.update())
    tex_compression: bpy.props.BoolProperty(name="Texture Compression", description="Enable texture compression", default=False, update=lambda self, context: self.update())
    render_resolution: bpy.props.IntProperty(name="Render Resolution", description="Sets the render resolution as a percentage of the base resolution", min=30, max=200, default=100, update=lambda self, context: self.update())

    render_drivers: bpy.props.EnumProperty(
        name="Render Driver",
        description="Select a render driver",
        items=[
            ("gl", "OpenGL", "", "", 0),
            ("vulkan", "Vulkan", "", "", 1),
            ("directx9", "DirectX", "Just For Windows", "", 2),
        ],
        default="gl",
        update=lambda self, context: self.update()
    )
    
    def init(self, context):
        self.node_input("NodeSocketString", "input_0", "", "")
        self.node_output("NodeSocketString", "output_0", "", "")

    def draw_buttons(self, context, layout):
        layout.prop(self, "chosen_graphic")
        if self.chosen_graphic == "preset":
            block = layout.box()
            block.prop(self, "gfx_preset")
        elif self.chosen_graphic == "custom":
            layout.prop(self, "render_resolution")
            layout.prop(self, "dynamic_lights")
            block = layout.box()
            if self.dynamic_lights:
                lines = block.row()
                lines.prop(self, "glow")
                lines.prop(self, "bloom")
                lines = block.row()
                lines.prop(self, "light_shafts")
                lines.prop(self, "dof")
                lines = block.row()
                lines.prop(self, "speed_streaks")
                lines.prop(self, "motion_blur")
                lines = block.row()
                lines.prop(self, "mlaa")
                lines.prop(self, "ssao")
                lines.prop(self, "ibl")
                lines = block.row()
                lines.prop(self, "hd_textures")
                lines.prop(self, "ssr")
            block.row().prop(self, "particles")
            block.row().prop(self, "animation_kart")
            block.row().prop(self, "tex_compression")
            block.row().prop(self, "lod", expand=True)
            block.row().prop(self, "shadow", expand=True)
        layout.prop(self, "render_drivers", expand=True)

    def process(self, context, id, path):
        # Check for input socket linked status and retrieve the value
        self.s_input = node.process(self, context, id, path)

        # Build the complete instruction with the input and properties
        if len(self.outputs) > 0 and hasattr(self.outputs[0], "default_value"): 
            self.s_output = ""
            if self.s_input != "":
                self.s_output += self.s_input + " "
            if self.chosen_graphic == "preset":
                self.s_output += f" --gfx-preset={self.gfx_preset}"
            elif self.chosen_graphic == "custom":
                if self.dynamic_lights:
                    self.s_output += f" --enable-dynamic-lights --rtt-scale={self.render_resolution}"
                    if self.glow: self.s_output += " --enable-glow"
                    if self.bloom: self.s_output += " --enable-bloom"
                    if self.light_shafts: self.s_output += " --enable-light-shaft"
                    if self.dof: self.s_output += " --enable-dof"
                    if self.speed_streaks: self.s_output += " --enable-speed-streaks"
                    if self.motion_blur: self.s_output += " --enable-motion-blur"
                    if self.mlaa: self.s_output += " --enable-mlaa"
                    if self.ssao: self.s_output += " --enable-ssao"
                    if self.ibl: self.s_output += " --enable-ibl"
                    if self.hd_textures: self.s_output += " --enable-hd-textures"
                    if self.ssr: self.s_output += " --enable-ssr"
                    if self.shadow == "none": self.s_output += " --shadows=0 --disable-pcss"
                    elif self.shadow == "low": self.s_output += " --shadows=512 --disable-pcss"
                    elif self.shadow == "medium": self.s_output += " --shadows=1024 --disable-pcss"
                    elif self.shadow == "high": self.s_output += " --shadows=2048 --disable-pcss"
                    elif self.shadow == "ultra": self.s_output += " --shadows=2048 --enable-pcss"
                else:
                    self.s_output += f" --disable-dynamic-lights --rtt-scale={self.render_resolution}"
                    self.s_output += " --disable-glow"
                    self.s_output += " --disable-bloom"
                    self.s_output += " --disable-light-shaft"
                    self.s_output += " --disable-dof"
                    self.s_output += " --disable-speed-streaks"
                    self.s_output += " --disable-motion-blur"
                    self.s_output += " --disable-mlaa" 
                    self.s_output += " --disable-ssao"
                    self.s_output += " --disable-ibl"
                    self.s_output += " --disable-hd-textures"
                    self.s_output += " --disable-ssr"
                    self.s_output += " --shadows=0 --disable-pcss"
                
                if self.particles: self.s_output += " --enable-particles"
                else: self.s_output += " --disable-particles"
                if self.lod == "very low": self.s_output += f" --geometry-level=0"
                elif self.lod == "low": self.s_output += f" --geometry-level=1"
                elif self.lod == "medium": self.s_output += f" --geometry-level=2"
                elif self.lod == "high": self.s_output += f" --geometry-level=3"
                elif self.lod == "very high": self.s_output += f" --geometry-level=4"
                elif self.lod == "ultra high": self.s_output += f" --geometry-level=5"
                if self.animation_kart: self.s_output += " --enable-animated-characters"
                else: self.s_output += " --disable-animated-characters"
                if self.tex_compression: self.s_output += " --enable-texture-compression"
                else: self.s_output += " --disable-texture-compression"

            if self.render_drivers == "gl": self.s_output += " --render-driver=gl"
            elif self.render_drivers == "vulkan": self.s_output += " --render-driver=vulkan"
            elif self.render_drivers == "directx9": self.s_output += " --render-driver=directx9"

            self.outputs[0].default_value = self.s_output
        return self.s_output


    def update(self):
        super().update()