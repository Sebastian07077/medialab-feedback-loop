extends Node3D
# Ferry-keyframe equivalent: deck, rails, two block characters, night key with shadows, lantern point light, fog, SSAO, glow.
var t := 0.0
var kip: Node3D
func box(p: Node3D, s: Vector3, pos: Vector3, col: Color, rough := 0.8, metal := 0.0) -> MeshInstance3D:
	var m := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = s; m.mesh = b
	var mat := StandardMaterial3D.new(); mat.albedo_color = col; mat.roughness = rough; mat.metallic = metal; m.material_override = mat
	m.position = pos; p.add_child(m); return m
func person(pos: Vector3, shirt: Color, skin: Color) -> Node3D:
	var n := Node3D.new(); n.position = pos; add_child(n)
	box(n, Vector3(.25, .72, .28), Vector3(-.16, .36, 0), Color(.08, .09, .14)); box(n, Vector3(.25, .72, .28), Vector3(.16, .36, 0), Color(.08, .09, .14))
	box(n, Vector3(.82, .9, .5), Vector3(0, 1.17, 0), shirt); box(n, Vector3(.22, .8, .24), Vector3(-.53, 1.2, 0), shirt); box(n, Vector3(.22, .8, .24), Vector3(.53, 1.2, 0), shirt)
	box(n, Vector3(.66, .62, .62), Vector3(0, 1.95, 0), skin); return n
func _ready() -> void:
	var env := WorldEnvironment.new(); var e := Environment.new()
	e.background_mode = Environment.BG_COLOR; e.background_color = Color(.03, .05, .09)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color(.25, .32, .45); e.ambient_light_energy = .35
	e.fog_enabled = true; e.fog_light_color = Color(.06, .1, .15); e.fog_density = .02
	e.ssao_enabled = true; e.glow_enabled = true; e.tonemap_mode = Environment.TONE_MAPPER_ACES; e.tonemap_exposure = 1.3
	env.environment = e; add_child(env)
	box(self, Vector3(10, .3, 24), Vector3(0, -.15, 0), Color(.35, .36, .38), .62, .5)
	for i in range(12): box(self, Vector3(.08, 1.0, .08), Vector3(4.8, .5, -11 + i * 2), Color(.8, .8, .78))
	var sea := box(self, Vector3(300, .1, 300), Vector3(0, -1.2, 0), Color(.04, .1, .14), .07, 0)
	kip = person(Vector3(-.3, 0, 1.2), Color(.62, .12, .14), Color(.85, .62, .45))
	var ans := person(Vector3(.9, 0, 0), Color(.27, .29, .34), Color(.9, .9, .9))
	var key := DirectionalLight3D.new(); key.light_color = Color(.62, .72, 1.0); key.light_energy = 1.6; key.shadow_enabled = true
	key.rotation_degrees = Vector3(-35, 140, 0); add_child(key)
	var lan := OmniLight3D.new(); lan.light_color = Color(.35, .6, 1.0); lan.light_energy = 3.0; lan.omni_range = 6; lan.shadow_enabled = true
	lan.position = Vector3(1.45, 1.2, .3); add_child(lan)
	var lamp := OmniLight3D.new(); lamp.light_color = Color(1, .82, .55); lamp.light_energy = 4.0; lamp.omni_range = 11; lamp.position = Vector3(-3, 3.2, -4); add_child(lamp)
	var cam := Camera3D.new(); cam.fov = 40; cam.position = Vector3(-3.6, 1.9, 6.8); add_child(cam); cam.look_at(Vector3(.3, 1.3, .5))
	cam.attributes = CameraAttributesPractical.new(); cam.attributes.dof_blur_far_enabled = true; cam.attributes.dof_blur_far_distance = 9
func _process(delta: float) -> void:
	t += delta; kip.rotation.y = .3 * sin(t * 2.0)
