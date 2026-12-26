extends Node3D

const TYPES = [
	"plain",
	"wall",
	"wood",
	"bark",
	"lawn",
	"stone",
	"brick",
	"tile",
	"leaf",
	"willow",
	"grass",
	"canopy",
	"print",
	"litprint",
	"glass",
	"litglass",
	"light",
	"ripples",
	"tower",
	"petals",
	"label",
	"litlabel",
	"pool"
]
const WORLD = preload("res://shaders/world.gdshader")
const TEX = {
	"labels": preload("res://art/campus.png"),
	"surface_tex": preload("res://art/surface.png"),
	"paving": preload("res://art/paving.png"),
	"plants": preload("res://art/plants.png"),
	"signs": preload("res://art/signs.png")
}
const CLOUD = preload("res://art/clouds.png")
const RADIAL = preload("res://art/radial.png")
@onready var eye = $Eye
@onready var ref_eye = $Reflection/VirtualEye
var sky_mat = ShaderMaterial.new()
var lake_mat = ShaderMaterial.new()
var leaf_mat = ShaderMaterial.new()
var mats = {}
var stage
var time_id := 0
var interior = {}
var details = []
var swimming = []
var layout: Dictionary
var t := 0.0
var yaw := 0.
var pitch := -.062
var sun_dir := Vector3(.32, .24, -1.).normalized()


func init_world():
	var env = Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	sky_mat.shader = preload("res://shaders/sky.gdshader")
	sky_mat.set_shader_parameter("clouds", CLOUD)
	env.sky.sky_material = sky_mat
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED
	$World.environment = env
	lake_mat.shader = preload("res://shaders/lake.gdshader")
	lake_mat.set_shader_parameter("mirror", $Reflection.get_texture())
	lake_mat.set_shader_parameter("wave", CLOUD)
	var solid_shader = Shader.new()
	solid_shader.code = WORLD.code.replace("discard;", "{}")
	for kind in TYPES:
		var mat = ShaderMaterial.new()
		mat.shader = WORLD if kind in ["leaf", "willow", "grass", "print", "litprint"] else solid_shader
		for key in TEX:
			mat.set_shader_parameter(key, TEX[key])
		mat.set_shader_parameter("kind", TYPES.find(kind))
		mat.set_shader_parameter("baked", light_mode)
		mat.set_shader_parameter("shadow_mask", preload("res://art/shadow.png"))
		mats[kind] = mat
		interior[kind] = mat.duplicate()
		interior[kind].set_shader_parameter("indoors", 1.)
	var ao = ShaderMaterial.new()
	ao.shader = preload("res://shaders/ao.gdshader")
	ao.set_shader_parameter("spot", RADIAL)
	mats["ao"] = ao
	interior["ao"] = ao


func apply_time():
	sun_dir = (
		[Vector3(.144, .294, -1), Vector3(.205, .283, -1), Vector3(.41, .887, -.54)][time_id].normalized()
	)
	last_fov = -1.
	$Sun.look_at(-sun_dir)

	flare_mat.set_shader_parameter("strength", [.60, 1.34, .093][time_id])
	for bulb in fixtures:
		bulb.light_energy = [.37, 1.34, 0.][time_id]
	for mat in mats.values() + interior.values() + [sky_mat, lake_mat, leaf_mat]:
		mat.set_shader_parameter("sun", sun_dir)
		mat.set_shader_parameter("night", float(time_id == 1))
		mat.set_shader_parameter("noon", float(time_id == 2))


func dress(model):
	for part in model.get_children():
		var inside = "Room" in str(part.name) or "Steps" in str(part.name)
		var reflected = (
			not inside
			and (
				str(part.name)
				not in [
					"Oval",
					"EastStand",
					"SportsGrove",
					"Perimeter",
					"SeventhWalk",
					"SouthGarden",
					"LectureCourt",
					"Skywalk"
				]
			)
		)
		var indoor_detail = "Room" in str(part.name) and part.name not in [&"GymRoom", &"PoolRoom"]
		var bounds = AABB()
		for m in part.get_children():
			if not m is MeshInstance3D or not mats.has(str(m.name)):
				continue
			m.material_override = (interior if inside else mats)[str(m.name)]
			m.layers = 3 if reflected else 1
			if part.name in [&"Skyline", &"Beyond"]:
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if m.name in [&"ao", &"ripples", &"grass", &"petals", &"lawn", &"stone"]:
				m.layers = 1
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if m.name in [&"petals", &"grass", &"ao"] or (light_mode and m.name == &"leaf"):
				m.visibility_range_end = (
					19. if light_mode and m.name != &"leaf" else (47. if light_mode else 44.)
				)
				m.visibility_range_end_margin = 2.5
			if (
				m.name == &"plain"
				and str(part.name) in ["Lilies", "Banks", "SouthGarden", "Courtyards", "LectureCourt"]
			):
				m.visibility_range_end = 35. if light_mode else 62.
				m.visibility_range_end_margin = 3.1
			var b = m.get_aabb()
			bounds = b if bounds.size == Vector3.ZERO else bounds.merge(b)
		if indoor_detail:
			details.append([part, bounds.position, bounds.end])
	return model


func build_world():
	stage = $Campus
	layout = JSON.parse_string(FileAccess.get_file_as_string("res://src/campus.json"))
	var file = FileAccess.open("res://src/paths.dat", FileAccess.READ)
	var n = file.get_32()
	grid = file.get_buffer(file.get_length() - 4).decompress(n, FileAccess.COMPRESSION_DEFLATE)
	assert(grid.size() == FIELD * (layout.places.size() + 1))
	for district in stage.get_children():
		dress(district)
	for i in 2:
		var swan = preload("res://scenes/swan.scn").instantiate()
		stage.add_child(swan)
		swimming.append(dress(swan))
	var surface = MeshInstance3D.new()
	surface.mesh = PlaneMesh.new()
	surface.mesh.size = Vector2(37, 29)
	surface.material_override = lake_mat
	surface.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	stage.add_child(surface)
	var drift = MultiMeshInstance3D.new()
	drift.multimesh = MultiMesh.new()
	drift.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	drift.multimesh.mesh = QuadMesh.new()
	drift.multimesh.mesh.size = Vector2(.048, .109)
	drift.multimesh.instance_count = 67
	for j in 67:
		drift.multimesh.set_instance_transform(j, Transform3D.IDENTITY)
	leaf_mat.shader = preload("res://shaders/drift.gdshader")
	drift.material_override = leaf_mat
	drift.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	drift.custom_aabb = AABB(Vector3(-24, 0, -20), Vector3(48, 8, 40))
	stage.add_child(drift)
	$Reflection.render_target_update_mode = SubViewport.UPDATE_DISABLED
	light_sources()
	go(0)
	apply_time()


var light_mode = false


func _ready():
	if OS.has_feature("web"):
		light_mode = bool(JavaScriptBridge.eval("!!window.lowPower"))
		var height = get_viewport().get_window().size.y
		get_viewport().scaling_3d_scale = clampf((460. if light_mode else 1000.) / height, .38, 1.)
		if light_mode:
			$Sun.shadow_enabled = false
			$Reflection.size = Vector2i(320, 200)
		else:
			$Reflection.size = Vector2i(640, 400)
	get_viewport().size_changed.connect(resize_mirror)
	resize_mirror()
	init_world()
	ui_start()
	build_world()
	if OS.has_feature("editor") and "--capture" in OS.get_cmdline_user_args():
		capture()


func resize_mirror():
	var aspect = get_viewport().get_visible_rect().size.aspect()
	var width = 384 if light_mode else (672 if OS.has_feature("web") else 864)
	$Reflection.size = Vector2i(width, clampi(roundi(width / aspect), 180, 1160))
	last_fov = -1.


func capture():
	static_camera = true
	var args = OS.get_cmdline_user_args()
	if "clean" in args:
		hud.photo_mode = true
	for key in args[1].split(","):
		go(int(key))
		time_id = int(args[2])
		apply_time()
		if args.size() > 8:
			eye.position = Vector3(float(args[3]), float(args[4]), float(args[5]))
			yaw = float(args[6])
			pitch = float(args[7])
		if "map" in args:
			hud.show_panel("map")
		if "clean" in args:
			hud.photo_mode = true
		for i in 3:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var frame = get_viewport().get_texture().get_image()
		var out = ProjectSettings.globalize_path("res://../scratch/")
		DirAccess.make_dir_recursive_absolute(out)
		out += args[-1].get_file()
		if "," in args[1]:
			out += key
		frame.save_jpg(out + ".jpg", .95)
		if "png" in args:
			frame.save_png(out + ".png")
	get_tree().quit()


func _process(delta):
	delta = minf(.12, delta)
	t += delta
	var from = feet
	walk(delta)
	update_action()
	var indoor = is_inside()
	ambience.update(delta, time_id == 1, indoor, feet, feet - from, current)
	for a in details:
		var separation = eye.position - eye.position.clamp(a[1], a[2])
		# A floor slab blocks the view of furnishings directly above and below.
		var covered = absf(separation.y) > 1.6 and absf(separation.x) + absf(separation.z) < .01
		a[0].visible = not covered and separation.length_squared() < (354. if light_mode else 1886.)
	for bulb in fixtures:
		bulb.visible = (
			not light_mode and time_id != 2 and eye.position.distance_squared_to(bulb.position) < 135.
		)
	fill.position = eye.position + Vector3.UP * .81
	fill.light_energy = lerpf(fill.light_energy, [.41, .84, .26][time_id] if indoor else 0., delta * 7.)
	remaining = maxf(0, (switch_end - Time.get_ticks_msec()) / 1000.)
	ceiling.light_energy = 1.56 if remaining > 0. else 0.
	for i in swimming.size():
		var k = t * .102 + i * 2.67
		swimming[i].position = Vector3(
			(-.49 if i == 0 else 1.685) + sin(k) * .649,
			.014 * sin(k * 9.),
			(8.57 if i == 0 else 7.05) + cos(k) * .543
		)
		swimming[i].rotation = Vector3(
			.024 * cos(7. * k), atan2(.54 * sin(k), .915 * cos(k)), .035 * sin(k * 5.)
		)
	eye.rotation = Vector3(pitch, yaw, 0)
	ref_eye.position = eye.position * Vector3(1, -1, 1)
	ref_eye.rotation = Vector3(-pitch, yaw, 0)
	ref_eye.fov = eye.fov
	var p = pos2()
	var heading = Vector2(sin(yaw), cos(yaw)).dot(p.normalized())
	var sight = p.length() < 20. or heading > clampf(.27 - 11. / maxf(1., p.length()), -.43, .22)
	if p.length() < (44. if light_mode else 79.) and sight and hud.panel == "":
		if (
			eye.transform != last_pose
			or last_fov != eye.fov
			or (not light_mode and Engine.get_process_frames() % 16 == 0)
		):
			$Reflection.render_target_update_mode = SubViewport.UPDATE_ONCE
			last_pose = eye.transform
			last_fov = eye.fov


var fill
var fixtures = []
var flare_mat = ShaderMaterial.new()
var ceiling
var remaining = 0.
var switch_end = 0


func light_sources():
	fixtures.clear()
	ceiling = null
	flare_mat.shader = preload("res://shaders/flare.gdshader")
	flare_mat.set_shader_parameter("mask", RADIAL)
	# Draw the light halos as a single instanced mesh.
	var marks = (layout.glow + layout.lamp).filter(func(p): return p[3] >= .21)
	var halos = MultiMeshInstance3D.new()
	var halo_batch = MultiMesh.new()
	halo_batch.transform_format = MultiMesh.TRANSFORM_3D
	halo_batch.mesh = QuadMesh.new()
	halo_batch.instance_count = marks.size()
	for i in marks.size():
		var p = marks[i]
		var basis = Basis.IDENTITY.scaled(Vector3.ONE * p[3] * 3.)
		halo_batch.set_instance_transform(i, Transform3D(basis, Vector3(p[0], p[1], p[2] + .034)))
	halos.multimesh = halo_batch
	halos.material_override = flare_mat
	halos.extra_cull_margin = 4.
	halos.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	stage.add_child(halos)
	for p in layout.lamp:
		fixtures.append(lantern(Vector3(p[0], p[1] - .24, p[2]), 6.25 if p[1] < 10. else 2.3))
	var c = layout.ceiling
	ceiling = lantern(Vector3(c[0], c[1], c[2]), 5.36)
	fill = lantern(eye.position, 5.3)
	fill.light_color = Color("ffdfad")


func lantern(p: Vector3, r: float):
	var bulb = OmniLight3D.new()
	stage.add_child(bulb)
	bulb.position = p
	bulb.light_color = Color("ffb355")
	bulb.omni_range = r
	bulb.omni_attenuation = 1.376
	bulb.light_energy = 0.
	return bulb


const HUD = preload("res://src/hud.gd")
var hud
var ambience = preload("res://src/ambience.gd").new()
var muted = false
var joy_id = -1
var joy_vec = Vector2.ZERO
var joy_origin = Vector2.ZERO
var look_id = -1
var dragged = 0.
var mouse_drag = false
var action = ""
var current = ""
var action_id = ""
var seated = false
var previous_pose = []
var bob = 0.
var last_tap = -1000
var static_camera = false
var last_pose = Transform3D()
var last_fov = 0.
const NOTES = {
	"bridge":
	["十四分钟", "九点四十下课，从三号楼和四号楼两头往中间跑。", "碰头的时候，离下一节课还剩十四分钟。", "正好够吃完两个包子，喝一杯豆浆。", "《五缺一》  第二十八章  ·  春天"],
	"pool": ["暑假夜场", "六点半到八点半，学生票五块，星期一休息。", "从池边走到门口，再往北拐，", "刚好经过那只橙色的小铁盒。", "《五缺一》  第十九章  ·  空校园"],
	"paddle": ["体育馆", "球拍还搁在网边，白球挨着拍柄。", "从这边出门，走过体育馆后墙，", "能看到游泳馆和两馆中间的那盏灯。", "榆州大学  ·  校园漫游补景"],
	"deck": ["第十条路", "五楼露台很少有人来。栏杆旁边排着花盆，", "把手机架在花盆上，正好可以拍到两个人。", "风吹过来，叶子先动了一下。", "《五缺一》  第十三章"],
	"books": ["工科书库", "那本最薄的《工程力学》翻到第一章，", "平面汇交力系。旁边有一个不锈钢饭盒，", "里面整整齐齐排着十几支削好的铅笔。", "《五缺一》  第八章、第十六章"],
	"track": ["周三上午十点", "东看台集合。定向越野，一共十二个点。", "两个人一组，计时按后到的那个人算。", "跑得快的那一个，总得停下来等一等。", "《五缺一》  第一章、第七章"],
	"tin": ["衣柜顶上的月饼盒", "被子袋后面有个红铁盒，边角已经掉漆。", "里面曾经存着一百八十三张旧便利贴。", "后来再数，已经是两百零五张。", "《五缺一》  八号楼 512 宿舍"],
	"log": ["第三百八十三行", "日期，到了几人，打几把，赢几把，备注。", "那一行写着五个人、两把、赢了一把。", "光标停在最后一格。", "《五缺一》  512 的开黑记录"],
	"stat": ["摊开的课本", "书翻到《数理统计》第二章。", "床帘垂下来，遮住桌子的一角，", "留了一道窄窄的灯光。", "《五缺一》  八号楼 512 宿舍"],
	"club": ["认路", "两人一组，从操场看台出发。", "十点前赶到八号楼，按后到的人算。", "先到的人坐着等。", "《五缺一》  第二十二章"],
	"sign": ["门边的手写纸条", "周五 19:00，来了就能玩。", "签到不用交钱。", "推门进去，桌上的游戏已经摆开了。", "《五缺一》  第五章"],
	"marker": ["第七条路", "从两座场馆中间穿过，头顶是灰色的管道。", "橙色的打卡器就藏在这条夹道里。", "出夹道，再沿小路走向宿舍区。", "《五缺一》  定向越野"],
	"meal": ["二食堂的长桌", "靠窗这一张，刚好能坐十个人。", "小炒肉的窗口也在二楼。盘子才放下，", "豆浆杯外面已经挂了一圈水珠。", "《五缺一》  第二章  ·  林老师"],
	"design": ["靠窗的图纸", "图上是两根交叉的凳腿。旁边还写着一行字。", "“先把人放稳了再谈别的。”", "尺寸是照着一只八块钱的马扎量的。", "《五缺一》  第九章至第十章"],
	"window": ["夜宵窗口", "晚上九点开，九点半关。", "两个包子，一个卤蛋，四块五。", "从这儿绕回八号楼，是第十八条路。", "《五缺一》  第十六章  ·  小声"],
	"bike": ["第十六条路", "从八号楼后面穿过晾被架，经过校医院侧门，", "再斜穿车棚和樟树底下的石板路。", "以前车棚锁着。从这边走能省四分钟。", "《五缺一》  第八章  ·  寒假"],
	"lamp": ["老张", "这盏充电灯有一截往前探的弯脖子。", "晚十一点整栋楼断电，它还能照着脚边一小块地。", "天台的门一直锁着。", "《五缺一》  第四章  ·  学费"],
	"clock": ["钟楼", "顺着湖边的路绕一圈，柳条底下能看见红屋顶。", "认准钟楼，背朝它站好，左手边是去二食堂的路。", "右手边是设计学院。", "榆州大学  ·  校园漫游补景"]
}


func ui_start():
	hud = HUD.new()
	hud.game = self
	var canvas = CanvasLayer.new()
	add_child(canvas)
	canvas.add_child(hud)
	add_child(ambience)


var feet = Vector3.ZERO
var room_name = ""


func area():
	var x = feet.x
	var z = feet.z
	var best = 99.
	room_name = ""
	for r in layout.rooms:
		if x < r[0] or z < r[1] or x > r[2] or z > r[3]:
			continue
		var d = absf(feet.y - r[4])
		if d >= best and "看台" in room_name:
			continue
		if d > best or d > (2.5 if "看台" in r[5] else 1.81 if r[5].ends_with("楼梯间") else .41):
			continue
		best = d
		room_name = r[5]
	if room_name != "":
		return {"图书馆 · 3楼": "图书馆 · 三楼工科书库", "设计学院 · 3楼": "设计学院 · 三楼专教", "二食堂 · 2楼": "二食堂 · 二楼长桌"}.get(
			room_name, room_name
		)
	if x > 2. and x < 39. and z < -29.:
		return "三号楼 · 连廊下" if x > 15. and x < 25. and z > -38. and z < -34. else "教学区 · 银杏路"
	if z > 50. and x > 15.:
		return "榆州大学 · 南园"
	if x > 54. and z > 30.:
		return "大学生活动中心 · 广场"
	if x > 40. and z > 28.:
		return "体育馆 · 游泳馆"
	if x > 38.:
		return "东操场 · 林荫道"
	if z > 23.86 and x > 15:
		return "学生公寓 · 八号楼"
	if z >= 21.1 and x < 16 and x > -20:
		return "榆州大学 · 第十六条路"
	if x < -21. and z > 1.:
		return "设计学院 · 后门"
	if x < -22. and z < -14.:
		return "图书馆 · 前庭"
	if x > 14. and z < -8.:
		return "榆州大学 · 二食堂"
	if z < -17.:
		return "榆州大学 · 钟楼"
	if z > 13. and abs(x) < 6.8:
		return "榆州大学 · 湖边长椅"
	return "榆州大学 · 环湖步道"


func is_inside():
	return (
		room_name != ""
		and not ("露台" in room_name or "操场" in room_name or "看台" in room_name or "夹道" in room_name)
	)


func stop_control():
	joy_id = -1
	joy_vec = Vector2.ZERO
	mouse_drag = false
	look_id = -1
	dragged = 0.


func go(id):
	stop_control()
	cancel_route()
	hud.show_panel("")
	seated = false
	eye.fov = 61.
	var dest = layout.places[id]
	feet = Vector3(dest[2], dest[3], dest[4])
	eye.position = feet + Vector3.UP * EYES
	yaw = dest[5]
	pitch = dest[6]
	hud.message_sec = 0.
	hud.queue_redraw()
	update_action()


func pos2():
	return Vector2(eye.position.x, eye.position.z)


var seat = []
const PROMPTS = {
	"bridge": "看看连廊上的早饭",
	"pool": "查看夜场时间",
	"paddle": "看看球拍",
	"lamp": "看看老张",
	"meal": "看看长桌",
	"design": "翻看设计图",
	"window": "看看夜宵窗口",
	"bike": "查看近路",
	"clock": "辨认方向",
	"club": "看看《认路》",
	"sign": "读手写纸条",
	"tin": "看看月饼铁盒",
	"log": "翻看开黑记录",
	"stat": "翻开数理统计",
	"track": "查看定向越野规则",
	"deck": "看看栏杆上的花盆",
	"books": "看看不锈钢饭盒",
	"marker": "查看打卡器"
}


func update_action():
	var prev = action
	var p = pos2()
	action_id = ""
	action = ""
	var best = 1.
	for a in layout.items:
		if absf(feet.y - a[2]) > .55:
			continue
		var d = p.distance_to(Vector2(a[1], a[3])) / a[4]
		if d < best:
			best = d
			action_id = a[0]
			action = PROMPTS[action_id]
	for a in layout.seats:
		if absf(feet.y - a[1]) > .24:
			continue
		var d = p.distance_to(Vector2(a[0], a[2])) / 2.2
		if d < best:
			best = d
			action_id = "seat"
			action = "坐在看台上" if a[0] > 92. else "坐在长椅上"
			seat = a
	if feet.y > 19.9 and action_id == "":
		action_id = "step"
		action = "续亮声控灯  " + str(ceili(remaining)) + " 秒" if remaining > 0. else "跺脚亮灯"
	if seated:
		action_id = "stand"
		action = "起身"
	var location = area()
	if prev != action or current != location:
		current = location
		hud.queue_redraw()


func interact():
	if action_id != "":
		cancel_route()
	match action_id:
		"seat":
			seated = true
			previous_pose = [eye.position, yaw, pitch]
			yaw = seat[3]
			eye.position = Vector3(seat[0] - .1 * sin(yaw), seat[1] + 1.23, seat[2] - .1 * cos(yaw))
			pitch = -.054
		"stand":
			seated = false
			eye.position = previous_pose[0]
			yaw = previous_pose[1]
			pitch = previous_pose[2]
		"step":
			ambience.stomp()
			switch_end = Time.get_ticks_msec() + 40000
			remaining = 40.
			hud.toast("声控灯亮了，四十秒后熄灭")
		_:
			if action_id == "marker":
				ambience.tap()
			if NOTES.has(action_id):
				hud.note = NOTES[action_id]
				hud.show_panel("note")
	update_action()


func command(id):
	match id:
		"camera":
			hud.photo()
		"time":
			time_id = (time_id + 1) % 3
			apply_time()
			hud.toast(["傍晚  ·  17:40", "夜晚  ·  21:50", "上午  ·  10:00"][time_id])
		"map", "help":
			stop_control()
			hud.show_panel(id if hud.panel != id else "")
		"close":
			hud.show_panel("")
		"sound":
			muted = not muted
			ambience.mute(muted)
			hud.toast("环境声已关闭" if muted else "环境声已开启")
		"act":
			interact()
		"stop":
			cancel_route()
		"direct":
			hud.direct = true
		"auto":
			hud.direct = false
		_:
			if id.begins_with("dest") or id.begins_with("spot"):
				var index = int(id.substr(4))
				if hud.direct:
					go(index)
				else:
					walk_to(index)
	hud.queue_redraw()


func _input(event):
	if hud == null:
		return
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_ESCAPE:
			if hud.panel != "":
				command("close")
			elif hud.photo_mode:
				command("camera")
			elif seated:
				interact()
			else:
				cancel_route()
		elif event.keycode == KEY_M:
			command("map")
		elif event.keycode == KEY_H:
			command("camera")
		elif hud.panel == "":
			match event.keycode:
				KEY_E:
					interact()
				KEY_T:
					command("time")
				KEY_F1:
					command("help")
				KEY_SPACE:
					if feet.y > 19.9:
						ambience.stomp()
						switch_end = Time.get_ticks_msec() + 40000
		return
	if event is InputEventMouse and event.device == -1:
		return
	if event is InputEventMouseButton or event is InputEventScreenTouch:
		var finger = event is InputEventScreenTouch
		var index = event.index if finger else -2
		if finger:
			hud.touch = true
		var p = event.position
		if not finger and event.button_index != MOUSE_BUTTON_LEFT:
			if hud.panel == "" and event.pressed:
				if event.button_index == MOUSE_BUTTON_WHEEL_UP:
					eye.fov = maxf(27., eye.fov - 4.)
				if event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
					eye.fov = minf(84., eye.fov + 4.)
			return
		if event.pressed:
			var id = hud.hit(p)
			if id != "" and not hud.photo_mode:
				command(id)
				return
			if hud.panel != "":
				return
			if finger and p.x < game_size().x * .37 and p.y > game_size().y * .48 and joy_id == -1:
				joy_id = index
				joy_origin = p
				joy_vec = Vector2.ZERO
			elif look_id == -1:
				look_id = index
				mouse_drag = not finger
				dragged = 0.
		else:
			if index == joy_id:
				joy_id = -1
				joy_vec = Vector2.ZERO
			if index == look_id:
				mouse_drag = false
				look_id = -1
				if dragged < 6:
					if hud.photo_mode:
						command("camera")
					elif Time.get_ticks_msec() - last_tap < 380:
						eye.fov = 61.
						pitch = -.09
					last_tap = Time.get_ticks_msec()
	elif event is InputEventScreenDrag or event is InputEventMouseMotion:
		if event is InputEventScreenDrag and event.index == joy_id:
			joy_vec = ((event.position - joy_origin) / 73.).limit_length()
		elif (
			(event is InputEventScreenDrag and event.index == look_id)
			or (event is InputEventMouseMotion and mouse_drag)
		):
			dragged += event.relative.length()
			yaw -= event.relative.x * .0039 * eye.fov / 61.
			pitch = clampf(pitch - event.relative.y * .0033 * eye.fov / 61., -1.39, 1.39)


func game_size():
	return get_viewport().get_visible_rect().size


func key_axis(plus, minus):
	return float(Input.is_physical_key_pressed(plus)) - float(Input.is_physical_key_pressed(minus))


# Shared 20 cm walk grid. Each layer stores height in decimetres plus one.
# Indexing agrees with tools/walk.py; zero represents a wall or open air.
const W = 780
const PLANE = W * 662
const FIELD = PLANE * 6
const BASE = .425
const EYES = 1.678
var grid: PackedByteArray
var route: PackedVector3Array
var route_id = -1
var next_point = 0
var distance_left = 0.
var look_timer = 0.


func cell_at(x: float, z: float, h: int) -> int:
	var ix = roundi((x + 50.) * 5.)
	var iz = roundi((z + 54.) * 5.)
	if ix < 0 or iz < 0 or ix >= W or iz >= 662:
		return -1
	var i = ix + iz * W + floori((h + 8) / 36.) * PLANE
	for offset in [0, PLANE, -PLANE]:
		var cell: int = i + offset
		if cell >= 0 and cell < FIELD and grid[cell] != 0 and absi(grid[cell] - 1 - h) <= 1:
			return cell
	return -1


func coord(i: int) -> Vector3:
	return Vector3((i % W) * .2 - 50., BASE + .1 * (grid[i] - 1), floori(float(i % PLANE) / W) * .2 - 54.)


func trace_path(id: int) -> PackedVector3Array:
	var path = PackedVector3Array()
	var i = cell_at(feet.x, feet.z, roundi((feet.y - BASE) * 10.))
	var target = layout.places[id]
	for k in 2400:
		if i < 0:
			break
		var p = coord(i)
		path.append(p)
		var code = grid[FIELD * (id + 1) + i] - 1
		if code < 0:
			if p.distance_to(Vector3(target[2], target[3], target[4])) < .2:
				return path
			break
		i = cell_at(p.x + (code % 3 - 1) * .2, p.z + (floori(code / 3.) - 1) * .2, grid[i] - 1)
	return PackedVector3Array()


func cancel_route():
	route_id = -1
	route.clear()
	next_point = 0
	distance_left = 0.
	hud.queue_redraw()


func walk_to(id: int):
	stop_control()
	if seated:
		interact()
	hud.show_panel("")
	cancel_route()
	route = trace_path(id)
	if route.is_empty():
		hud.toast("这里暂时无法寻路")
		return
	route_id = id
	var last = feet
	for p in route:
		distance_left += last.distance_to(p)
		last = p
	look_timer = 0.
	hud.message_sec = 0.


func follow_route(dt: float):
	var dest = layout.places[route_id]
	var goal_yaw = dest[5]
	var goal_pitch = dest[6]
	var turn = 1.
	var speed = 3.1 if is_inside() else 4.8
	if next_point < route.size() and distance_left > 1.1:
		var ahead = route[mini(next_point + 5, route.size() - 1)] - feet
		var slope = (route[mini(next_point + 9, route.size() - 1)] - feet).y
		if absf(slope) > .15:
			speed = 2.46
		goal_pitch = clampf(-.118 + slope * .34, -.524, .167)
		goal_yaw = atan2(-ahead.x, -ahead.z)
		turn = clampf(1.24 - absf(angle_difference(yaw, goal_yaw)) * .68, .105, 1.)
	if mouse_drag or look_id != -1:
		look_timer = 1.8
	look_timer -= dt
	if look_timer <= 0.:
		var yaw_delta = angle_difference(yaw, goal_yaw) * (1. - exp(-dt * 6.8))
		yaw += clampf(yaw_delta, -dt * 2.75, dt * 2.75)
		pitch = lerpf(pitch, goal_pitch, 1. - exp(-dt * 5.4))
	else:
		turn = 1.
	var step = dt * speed * turn
	if Input.is_physical_key_pressed(KEY_SHIFT):
		step *= 1.6
	while step > 0. and next_point < route.size():
		var p = route[next_point]
		var d = feet.distance_to(p)
		feet = feet.move_toward(p, step)
		distance_left = maxf(0., distance_left - minf(d, step))
		if step >= d:
			next_point += 1
		step -= d
	if (
		next_point == route.size()
		and (
			look_timer > 0.
			or (absf(angle_difference(yaw, goal_yaw)) < .025 and absf(pitch - goal_pitch) < .022)
		)
	):
		cancel_route()
		hud.toast("已到达  ·  " + dest[1])
	hud.queue_redraw()


func attempt(x: float, z: float) -> bool:
	var cell = cell_at(x, z, roundi((feet.y - BASE) * 10.))
	if cell < 0:
		return false
	feet = Vector3(x, BASE + (grid[cell] - 1) * .1, z)
	return true


func walk(dt):
	if hud.panel != "" or static_camera:
		return
	var turn = Vector2(key_axis(KEY_LEFT, KEY_RIGHT), key_axis(KEY_UP, KEY_DOWN))
	var axes = Vector2(key_axis(KEY_D, KEY_A), key_axis(KEY_S, KEY_W)) + joy_vec
	if axes.length() > .09 or turn.length() > .09:
		if route_id >= 0:
			cancel_route()
	yaw += turn.x * dt * 1.784
	pitch = clampf(pitch + turn.y * dt * 1.13, -1.39, 1.39)
	if axes.length() > .09:
		if seated:
			interact()
		var speed = 2.57 if is_inside() else 3.67
		if Input.is_physical_key_pressed(KEY_SHIFT):
			speed *= 1.755
		var motion = axes.limit_length().rotated(-yaw) * speed * dt
		var n = maxi(1, ceili(motion.length() / .064))
		motion /= n
		for j in n:
			attempt(feet.x + motion.x, feet.z)
			attempt(feet.x, feet.z + motion.y)
		bob += dt * speed * 2.9
	elif route_id >= 0:
		follow_route(dt)
	if not seated:
		eye.position.x = feet.x
		eye.position.z = feet.z
		var head = feet.y + EYES + (.014 * sin(bob) if axes.length() > .09 else 0.)
		eye.position.y = lerpf(eye.position.y, head, 1. - exp(-dt * 15.))
