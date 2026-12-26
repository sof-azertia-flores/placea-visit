extends Control
# All overlay geometry is in logical pixels. The same hit areas accept mouse and touch.
const UI = preload("res://art/ui.otf")
const BOOK = preload("res://art/serif.otf")
const INK = preload("res://art/brush.ttf")
const PAPER = Color("fff8e6")
const GOLD = Color("f9ce83")
const TEAL = Color("214640")
const DARK = Color("102c30c7")
const LINE = Color("fbecc36b")
const DESTS = [
	"湖边长椅",
	"八号楼 · 512 宿舍",
	"八号楼 · 六楼半",
	"图书馆 · 三楼工科书库",
	"图书馆 · 五楼露台",
	"操场 · 东看台",
	"大学生活动中心 · 桌游社",
	"第七条路 · 两馆夹道",
	"二食堂 · 二楼长桌",
	"二食堂 · 夜宵窗口",
	"设计学院 · 三楼专教",
	"第十六条路 · 车棚",
	"八号楼下",
	"第九条路 · 空中连廊",
	"游泳馆 · 25 米泳池",
	"体育馆 · 乒乓球室"
]
const CLOCK = ["17:40", "21:50", "10:00"]
const HELP = [
	["W A S D", "沿当前视角行走，按住 Shift 加快脚步"],
	["拖动鼠标", "环顾四周，也可以用方向键转动视角"],
	["滚轮", "拉近或拉远视野，双击画面恢复视角"],
	["E", "靠近长椅或物件互动，六楼半可按空格亮灯"],
	["M", "选地点沿路步行，移动或转向可随时接手"],
	["T", "切换上午、傍晚与夜间"],
	["H", "进入取景模式，单击画面恢复界面"],
	["Esc", "关闭面板、起身或停止自动步行"]
]
var game
var direct = false
var hits = {}
var panel = ""
var hover = ""
var photo_mode = false
var filming = false
var message = ""
var message_sec = 0.
var touch = false
var shade
var map_center = Vector2.ZERO
var note = []


func _ready():
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	shade = ColorRect.new()
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	shade.material = ShaderMaterial.new()
	shade.material.shader = preload("res://shaders/shade.gdshader")
	add_child(shade)
	shade.show_behind_parent = true
	touch = DisplayServer.is_touchscreen_available()


func _process(dt):
	message_sec -= dt

	var next = hit(get_local_mouse_position()) if not touch else ""
	if next != hover:
		hover = next
		Input.set_default_cursor_shape(
			Input.CURSOR_POINTING_HAND if not hover.is_empty() else Input.CURSOR_ARROW
		)
		queue_redraw()
	if message_sec > -.3 or panel == "map" or touch:
		queue_redraw()


func hit(p):
	for k in hits:
		if hits[k].has_point(p):
			return k
	return ""


func toast(s):
	message = s
	message_sec = 2.3
	queue_redraw()


func show_panel(kind):
	panel = kind
	hover = ""
	photo_mode = false
	queue_redraw()


func photo():
	photo_mode = not photo_mode
	panel = ""
	queue_redraw()


func box(r: Rect2, fill, radius = 0, border = Color.TRANSPARENT, width = 1):
	var s = StyleBoxFlat.new()
	s.bg_color = fill
	s.set_corner_radius_all(int(radius))
	if border.a > 0:
		s.set_border_width_all(width)
		s.border_color = border
	draw_style_box(s, r)


func txt(s, p, sz = 20, color = PAPER, font = UI, center = false, shadow = false):
	var pos = Vector2(p)
	if center:
		pos.x -= font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x * .5
	pos.y += (font.get_ascent(sz) - font.get_descent(sz)) * .5 - 1.
	if shadow:
		draw_string(font, pos + Vector2(1, 2), s, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, Color("061210a8"))
	draw_string(font, pos, s, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, color)


func ring(p, r, c, w = 2.):
	draw_arc(p, r, 0, TAU, 52, c, w, true)


func line(ps, c, w = 2.):
	draw_polyline(PackedVector2Array(ps), c, w, true)


func icon(id, p, c = PAPER, k = 1.0):
	draw_set_transform(p, 0., Vector2.ONE * k)
	var z = Vector2.ZERO
	match id:
		"time":
			if game.time_id == 1:
				draw_arc(z, 11, -.28, 4.42, 40, c, 2., true)
				draw_arc(Vector2(7, -7), 10, 1.2, 3.46, 28, c, 2., true)
				line([Vector2(6, -11), Vector2(6, -5)], c)
				line([Vector2(3, -8), Vector2(9, -8)], c)
			else:
				if game.time_id == 0:
					draw_arc(Vector2(0, 4), 8, PI, TAU, 32, c, 2., true)
					line([Vector2(-14, 5), Vector2(14, 5)], c)
					line([Vector2(-8, 10), Vector2(8, 10)], c)
				else:
					ring(z, 7, c)
				for i in 5 if game.time_id == 0 else 8:
					var v = Vector2.from_angle(i * PI * .25 + PI)
					var u = Vector2(0, 4 if game.time_id == 0 else 0)
					line([u + v * 11, u + v * 14.6], c)
		"sound":
			line(
				[
					Vector2(-13, -4),
					Vector2(-7, -4),
					Vector2(0, -10),
					Vector2(0, 10),
					Vector2(-7, 4),
					Vector2(-13, 4),
					Vector2(-13, -4)
				],
				c,
				2.1
			)
			if game.muted:
				line([Vector2(5, -4), Vector2(13, 4)], c)
				line([Vector2(5, 4), Vector2(13, -4)], c)
			else:
				for i in [7, 12]:
					draw_arc(z, i, -.84, .84, 19, c, 2., true)
		"camera":
			line(
				[
					Vector2(-13, -7),
					Vector2(-6, -7),
					Vector2(-4, -11),
					Vector2(4, -11),
					Vector2(6, -7),
					Vector2(13, -7),
					Vector2(13, 10),
					Vector2(-13, 10),
					Vector2(-13, -7)
				],
				c
			)
			ring(Vector2(0, 1.5), 5, c)
		"help":
			txt("?", Vector2(0, -.5), 25, c, BOOK, true)
		"close":
			line([Vector2(-7, -7), Vector2(7, 7)], c)
			line([Vector2(-7, 7), Vector2(7, -7)], c)
		"mouse":
			box(Rect2(-8, -13, 16, 26), Color.TRANSPARENT, 8, c, 2)
			line([Vector2(0, -7), Vector2(0, -1)], c, 2.5)
		"pin":
			draw_arc(Vector2(0, -4), 8.1, PI - .62, PI * 2.0 + .62, 35, c, 2., true)
			line([Vector2(-6.6, .69), Vector2(0, 10.3), Vector2(6.6, .69)], c)
			draw_circle(Vector2(0, -4), 2.83, c)
		"map":
			line(
				[
					Vector2(-15, -9),
					Vector2(-5, -13),
					Vector2(5, -9),
					Vector2(15, -13),
					Vector2(15, 9),
					Vector2(5, 13),
					Vector2(-5, 9),
					Vector2(-15, 13),
					Vector2(-15, -9)
				],
				c,
				2.1
			)
			for j in [-1, 1]:
				line([Vector2(5 * j, -11 + 2 * j), Vector2(5 * j, 11 + 2 * j)], c)
		"exit":
			line([Vector2(1, -11), Vector2(11, -11), Vector2(11, 11), Vector2(1, 11)], c)
			line([Vector2(4, 0), Vector2(-13, 0), Vector2(-6, 7)], c)
			line([Vector2(-13, 0), Vector2(-6, -7)], c)
	draw_set_transform(Vector2.ZERO)


func btn(id, p, w, fill = DARK):
	var rect = Rect2(p - Vector2(w / 2., 28), Vector2(w, 56))
	hits[id] = rect.grow(3)
	box(rect, Color("315650f5") if hover == id else fill, 29, GOLD if hover == id else LINE)


func key(s, x, y, w):
	box(Rect2(x - w * .5, y - 14, w, 28), Color("192e344a"), 6, Color("fff9e9c2"), 1)
	txt(s, Vector2(x, y), 16, PAPER, UI, true, true)


func _draw():
	hits.clear()
	if photo_mode:
		return
	var W = size.x
	var H = size.y
	var mid = size * .5
	var compact = touch or W < 1190
	# Title, vermilion seal and location.
	txt("五缺一", Vector2(42, 58), 62, PAPER, INK, false, true)
	box(Rect2(237, 35, 25, 48), Color("b4422c"), 4, Color("f4cb99"), 1)
	txt("榆", Vector2(249, 47), 18, PAPER, BOOK, true)
	txt("大", Vector2(249, 68), 18, PAPER, BOOK, true)
	icon("pin", Vector2(55, 114), GOLD, .87)
	txt(game.area(), Vector2(76, 113), 21, PAPER, BOOK, false, true)
	if filming:
		if game.route_id >= 0:
			var dist = (
				"步行至  " + game.layout.places[game.route_id][1] + "   " + str(ceili(game.distance_left)) + " m"
			)
			var wid = UI.get_string_size(dist, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x + 64.
			var pos = Vector2(W - 40. - wid * .5, 61.)
			box(Rect2(pos - Vector2(wid * .5, 26), Vector2(wid, 52)), DARK, 26, LINE)
			txt(dist, pos, 20, PAPER, UI, true)
		return
	var p = Vector2(W - 334, 59)
	btn("time", p, 152)
	icon("time", p - Vector2(44, 0), GOLD)
	txt(CLOCK[game.time_id], p + Vector2(9, 0), 23, PAPER, UI, true)
	line([p + Vector2(48, -3), p + Vector2(53, 2), p + Vector2(58, -3)], PAPER, 1.8)
	for i in 3:
		var id = ["sound", "camera", "help"][i]
		p = Vector2(W - 212 + 74 * i, 59)
		btn(id, p, 56)
		icon(id, p)
	if game.route_id >= 0:
		var text = (
			"步行至  " + game.layout.places[game.route_id][1] + "   " + str(ceili(game.distance_left)) + " m"
		)
		var wid = UI.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 19).x + 100.
		p = Vector2(mid.x, 59)
		btn("stop", p, wid)
		icon("pin", p - Vector2(wid * .5 - 28, 0), GOLD, .86)
		txt(text, p, 19, PAPER, UI, true)
		icon("close", p + Vector2(wid * .5 - 28, 0), PAPER, .89)
	if hover in ["time", "sound", "camera", "help"] and panel == "":
		var tips = {
			"time": "切换时段  T",
			"sound": "开启环境声" if game.muted else "关闭环境声",
			"camera": "隐藏界面  H",
			"help": "操作说明"
		}
		var tip_x = min(hits[hover].get_center().x, W - 92)
		box(Rect2(tip_x - 72, 102, 144, 40), DARK, 12)
		txt(tips[hover], Vector2(tip_x, 122), 17, PAPER, UI, true)
	if compact:
		var jp = game.joy_origin if game.joy_id != -1 else Vector2(146, H - 146)
		draw_circle(jp, 82., Color("182f3547"))
		ring(jp, 82, Color("ffffff80"))
		draw_circle(jp + game.joy_vec * 63, 34, Color("fffbef96"))
		if game.joy_id == -1:
			txt("移动", jp, 19, TEAL, BOOK, true)
	else:
		var h = H - 59
		for j in range(4):
			key(["W", "A", "S", "D"][j], 58 + 32 * j, h, 27)
		txt("移动", Vector2(182, h), 19, PAPER, UI, false, true)
		icon("mouse", Vector2(267, h), PAPER, .96)
		txt("拖动视角", Vector2(288, h), 19, PAPER, UI, false, true)
		key("Shift", 436, h, 57)
		txt("快走", Vector2(479, h), 19, PAPER, UI, false, true)
	var mp = Vector2(W - 152, H - 62)
	btn("map", mp, 218, Color("143b3deb"))
	icon("map", mp - Vector2(72, 0), GOLD, .91)
	txt("校园地图", mp - Vector2(4, 0), 21, PAPER, BOOK, true)
	key("M", mp.x + 72, mp.y, 30)
	if game.action != "":
		var label = game.action
		var w = UI.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x + 102
		var cp = Vector2(mid.x, H - 137)
		btn("act", cp, w)
		key("E", cp.x - w * .5 + 36, cp.y, 28)
		txt(label, cp + Vector2(17, 0), 21, PAPER, UI, true)
	if message_sec > 0.:
		var span = UI.get_string_size(message, HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x + 66
		box(Rect2(mid.x - span * .5, 112, span, 54), DARK, 27)
		txt(message, Vector2(mid.x, 139), 21, PAPER, BOOK, true)
	if panel != "":
		hits.clear()
		draw_rect(Rect2(Vector2.ZERO, size), Color("0e1c21a8"))
		overlay(mid)


func overlay(center):
	var paper_dim = (
		Vector2(1288, 824)
		if panel == "map"
		else (Vector2(830, 719) if panel == "help" else Vector2(804, 409))
	)
	var r = Rect2(center - paper_dim * .5, paper_dim)
	box(Rect2(r.position + Vector2(6, 12), r.size), Color("081a203b"), 24)
	box(r, Color("f7efda"), 21, Color("eed5ae"), 2)
	box(r.grow(-12), Color.TRANSPARENT, 14, Color("c9b486"))
	var pos = r.position
	var title = "榆大漫游图" if panel == "map" else ("漫游指南" if panel == "help" else note[0])
	txt(title, pos + Vector2(46, 62), 46, TEAL, INK)
	var close = pos + Vector2(paper_dim.x - 59, 59)
	hits["close"] = Rect2(close - Vector2(30, 30), Vector2(60, 60))
	draw_circle(close, 23, Color("dfcda9") if hover == "close" else Color("eee1c6"))
	icon("close", close, TEAL)
	line([pos + Vector2(45, 108), pos + Vector2(paper_dim.x - 45, 108)], Color("bbab88"), 1)
	if panel == "map":
		txt("选地点即刻定位" if direct else "选地点沿路步行，随时可以接手方向", pos + Vector2(310, 65), 20, Color("716b56"))
		box(Rect2(pos + Vector2(874, 35), Vector2(293, 52)), Color("e8ddc3"), 26)
		for i in 2:
			var id = ["auto", "direct"][i]
			var rr = Rect2(pos + Vector2(875 + i * 145, 36), Vector2(145, 50))
			hits[id] = rr
			var active = (i == 1) == direct
			if active:
				box(rr, TEAL, 25)
			txt(["沿路步行", "直接定位"][i], rr.get_center(), 20, PAPER if active else TEAL, UI, true)
		paint_map(pos)
	elif panel == "help":
		var list = (
			HELP
			if not touch
			else [
				["左侧摇杆", "按住并拖动摇杆行走"],
				["拖动屏幕", "环顾四周，双击恢复视野"],
				["靠近物件", "轻触下方提示互动"],
				["校园地图", "点选地图上的地点即可前往"],
				["右上角时钟", "切换上午、傍晚与夜间"],
				["相机图标", "隐藏界面，轻触画面恢复"],
				["停止步行", "轻点上方路线提示或重新推动摇杆"],
				["横向游览", "横屏时可以看到更宽的景色"]
			]
		)
		for i in list.size():
			txt(list[i][0], pos + Vector2(57, 157 + i * 61), 22, TEAL, BOOK)
			txt(list[i][1], pos + Vector2(239, 157 + i * 61), 21, Color("594a3d"))
		txt("《五缺一》   /   榆州大学", pos + Vector2(58, 661), 20, Color("a1653c"), BOOK)
	else:
		for i in range(1, note.size() - 1):
			txt(note[i], pos + Vector2(53, 146 + i * 42), 23, Color("494437"), BOOK)
		txt(note[-1], pos + Vector2(54, 341), 19, Color("a16341"), BOOK)


const SCALE = 4.42
const OFFSET = Vector2(337, 383)


func xy(x, z):
	return map_center + Vector2(x, z) * SCALE


func ellipse(p, x, y, c):
	var pts = PackedVector2Array()
	for i in 80:
		pts.append(p + Vector2(x * cos(i * TAU / 80.), y * sin(i * TAU / 80.)) * SCALE)
	draw_colored_polygon(pts, c)


func paint_map(o):
	map_center = o + OFFSET
	box(Rect2(o + Vector2(40, 132), Vector2(827, 603)), Color("d8dfba"), 18, Color("bdc498"), 1)
	var rng = RandomNumberGenerator.new()
	rng.seed = 1234
	for i in 320:
		var pt = xy(rng.randf_range(-61, 113), rng.randf_range(-52, 75))
		draw_circle(pt, rng.randf_range(5, 15), Color("6c905843"))
	for a in game.layout.paths:
		var p = xy(a[0], a[1])
		box(Rect2(p, xy(a[2], a[3]) - p), Color("fff7da"), 3)
	var c = map_center
	ellipse(c, 22.6, 19., Color("fff7da"))
	ellipse(c, 19.6, 16., Color("8eaf76"))
	ellipse(c, 18.2, 14.6, Color("5ca095"))
	ellipse(c, 16.7, 13., Color("82bbae"))
	for i in 5:
		var pt = c + Vector2(-40 + i % 2 * 32, -28 + i * 14)
		line([pt, pt + Vector2(50, 0)], Color("e3efcd88"), 1.7)
	box(Rect2(xy(14.9, -37.7), Vector2(54, 18)), Color("bf9358"), 2)
	for a in [
		[3, -46.4, 12.2, 12.4],
		[25, -46.4, 12.2, 12.4],
		[-46.2, -40., 22.6, 14],
		[-21.6, -39, 23.2, 11],
		[14.4, -28, 22.6, 12],
		[-39., 4., 13., 23.6],
		[21.2, 30, 20.8, 12.4],
		[43.65, 32, 10.66, 7.1],
		[43.65, 43.1, 10.66, 29.9],
		[56, 36, 22.6, 13],
		[-5, 28, 9, 5],
		[-14, 25, 7, 4],
		[90, -27, 9, 36]
	]:
		var rect = Rect2(xy(a[0], a[1]), Vector2(a[2], a[3]) * SCALE)
		box(rect, Color("b07c56"), 4)
		box(rect.grow(-4), Color("daaa72"), 3)
	# The two semicircles join the straights just outside the grass.
	var field = xy(65, -9)
	for i in 4:
		var radius = (24.2 - i * 2.05) * SCALE
		var ink = [Color("be6952"), Color("cd7a5f"), Color("d88e69"), Color("a9bd78")][i]
		draw_rect(Rect2(field - Vector2(radius, 14 * SCALE), Vector2(2 * radius, 28 * SCALE)), ink)
		for d in [-1, 1]:
			var mid = field + Vector2(0, d * 14 * SCALE)
			draw_circle(mid, radius, ink)
			draw_arc(mid, radius, 0 if d > 0 else PI, PI if d > 0 else TAU, 40, Color("f8e5be"), 1.4, true)
			line(
				[field + Vector2(d * radius, -14 * SCALE), field + Vector2(d * radius, 14 * SCALE)],
				Color("f8e5be"),
				1.4
			)
	var grass = Rect2(field - Vector2(68, 116), Vector2(136, 232))
	draw_rect(grass, Color("f7efce"), false, 1.5)
	line([field - Vector2(68, 0), field + Vector2(68, 0)], Color("f7efce"), 1.5)
	ring(field, 22., Color("f7efce"), 1.5)
	for d in [-1, 1]:
		draw_rect(Rect2(field + Vector2(-35, 100 * d - 16), Vector2(70, 32)), Color("f7efce"), false, 1.5)
	for a in [
		["图书馆", -35, -45],
		["钟楼", -10, -33.5],
		["三号楼", 8.9, -40],
		["四号楼", 31.2, -40],
		["设计学院", -33, 32],
		["八号楼", 27, 48.9],
		["南园", 68, 61],
		["操场", 65, -18],
		["活动中心", 87, 44]
	]:
		txt(a[0], xy(a[1], a[2]), 16 if "号楼" in a[0] else 19, TEAL, BOOK, true)
	var north = xy(-45, -9)
	txt("N", north - Vector2(0, 25), 17, TEAL, BOOK, true)
	draw_colored_polygon(
		[north + Vector2(-9, 20), north + Vector2(0, -10), north + Vector2(9, 20), north + Vector2(0, 12)],
		TEAL
	)
	var highlighted = -1
	if hover.begins_with("spot") or hover.begins_with("dest"):
		highlighted = int(hover.substr(4))
	if not direct and (highlighted >= 0 or game.route_id >= 0):
		var route = game.trace_path(highlighted if highlighted >= 0 else game.route_id)
		var linepts = PackedVector2Array()
		for i in range(0, route.size(), 3):
			linepts.append(xy(route[i].x, route[i].z))
		if linepts.size() > 1:
			line(linepts, Color("fcf5d4"), 8.)
			line(linepts, Color("bd502d"), 4.)
	var offsets = {
		0: Vector2(-36, -5),
		1: Vector2(12, 7),
		2: Vector2(-4, 4),
		3: Vector2(23, -18),
		4: Vector2(-36, -18),
		9: Vector2(-6, 8),
		11: Vector2(26, 8),
		12: Vector2(-10, 0),
		13: Vector2(20, 0),
		14: Vector2(16, 66),
		15: Vector2(44, -28),
		7: Vector2(30, 6)
	}
	for i in DESTS.size():
		var place = game.layout.places[i]
		var id = "dest" + str(i)
		var r = Rect2(o + Vector2(887, 127 + i * 38.2), Vector2(361, 38))
		hits[id] = r
		var hot = highlighted == i
		if hot:
			box(r, Color("ebd8b1"), 11)
		var center = xy(place[2], place[4]) + offsets.get(i, Vector2.ZERO)
		hits["spot" + str(i)] = Rect2(center - Vector2(22, 22), Vector2(44, 44))
		if offsets.has(i):
			line([xy(place[2], place[4]), center], TEAL, 1.6)
		var color = Color("b94b2d") if hot else TEAL
		for pt in [r.get_center() + Vector2(-153, 0), center]:
			draw_circle(pt, 18, PAPER)
			draw_circle(pt, 15.6, color)
			txt(str(i + 1), pt, 17, PAPER, UI, true)
		txt(DESTS[i], r.get_center() + Vector2(-122, 0), 19, color, BOOK)
		if i < DESTS.size() - 1:
			line([r.end - Vector2(305, 0), r.end - Vector2(8, 0)], Color("bead836b"), 1.)
	var p = xy(game.eye.position.x, game.eye.position.z)
	var dir = Vector2(-sin(game.yaw), -cos(game.yaw))
	draw_circle(p, 12, PAPER)
	draw_circle(p, 8, Color("d24a32"))
	line([p + dir * 2, p + dir * 18], Color("d24a32"), 4.5)
	draw_circle(o + Vector2(54, 772), 7, Color("d24a32"))
	txt("当前位置    " + game.area(), o + Vector2(74, 772), 19, TEAL, BOOK)
	txt("校园示意图", o + Vector2(748, 772), 17, Color("726c5c"))
	txt("点选编号或右侧地名", o + Vector2(903, 772), 18, Color("895634"))
