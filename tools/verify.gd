extends SceneTree

var g
var failed = 0
var stage_id


func check(ok, msg):
	if not ok:
		push_error(msg)
		failed += 1
	else:
		print("OK  ", msg)


func _initialize():
	call_deferred("test")


func test():
	g = load("res://Main.tscn").instantiate()
	root.add_child(g)
	await process_frame
	g.set_process(false)
	stage_id = g.stage.get_instance_id()
	check(g.stage.get_child_count() >= 4 and g.swimming.size() == 2, "one campus and both swans")
	check(g.grid.size() == g.FIELD * (1 + g.layout.places.size()), "walk surface and routes loaded")
	check(g.hud.direct == false, "walk by default")
	var n = g.layout.places.size()
	var routes = 0
	var frames = 0
	var peak = 0.
	for i in n:
		var ok = true
		for j in n:
			if i == j:
				continue
			g.go(i)
			var start = g.feet
			g.command("map")
			g.command("dest" + str(j))
			if g.route_id != j or g.feet != start or g.hud.panel != "":
				ok = false
				print("No route ", i, " to ", j)
				continue
			var f = 0
			while g.route_id != -1 and f < 5000:
				var pos = g.feet
				g.walk(.04)
				if f % 3 == 0:
					g.area()
				var step = g.feet.distance_to(pos)
				peak = maxf(peak, step)
				if step > .193 or absf(pos.y - g.feet.y) > .089 or not g.feet.is_finite():
					print("Unexpected step ", pos, " to ", g.feet, " from ", i, " to ", j)
					ok = false
					break
				f += 1
			var p = g.layout.places[j]
			if (
				g.route_id != -1
				or g.feet.distance_to(Vector3(p[2], p[3], p[4])) > .2
				or stage_id != g.stage.get_instance_id()
			):
				ok = false
				print("Incomplete ", i, " to ", j, " at ", g.feet)
			else:
				routes += 1
			frames += f
		check(ok, "continuous routes from " + g.layout.places[i][1])
	print(
		"Completed ", routes, " / ", n * (n - 1), " routes, ", frames, " time steps, max displacement ", peak
	)
	check(routes == n * (n - 1), "all ordered pairs")
	g.go(0)
	g.command("map")
	g.command("direct")
	g.command("dest1")
	check(g.current.contains("512") and stage_id == g.stage.get_instance_id(), "optional map positioning")
	g.command("auto")
	g.walk_to(3)
	for i in range(7):
		g.walk(.05)
	var mid = g.feet
	g.joy_vec = Vector2(1., 0.)
	g.walk(.05)
	check(g.route_id == -1 and g.feet.distance_to(mid) < .22, "manual control overrides route")
	g.joy_vec = Vector2.ZERO
	g.go(12)
	g.walk_to(1)
	var seen_steps = false
	for i in range(300):
		g.walk(.05)
		if g.feet.y > 1.5:
			seen_steps = true
			break
	g.command("stop")
	check(seen_steps and g.route_id == -1 and g.trace_path(1).size() > 0, "redirect on stairs")
	# Manually traverse the first flight and its half landing in both directions.
	var a = g.layout.ramps.filter(func(r): return absf(r[0] - 22.605) < .01 and r[1] < .5)[0]
	g.feet = Vector3(a[0], a[1], a[2] - .56)
	g.eye.position = g.feet + Vector3.UP * g.EYES
	g.yaw = PI
	g.area()
	g.joy_vec = Vector2(0, -1)
	for i in 36:
		g.walk(.05)
	check(absf(g.feet.y - 2.225) < .02, "manual ascent")
	g.joy_vec = Vector2(0, 1)
	for i in 36:
		g.walk(.05)
	check(absf(g.feet.y - .425) < .02, "manual descent")
	# The bridge deck and the path under it share the same footprint.
	# Cross both using only normal walking input, then push against a rail.
	g.feet = Vector3(14., 4.025, -36.)
	g.eye.position = g.feet + Vector3.UP * g.EYES
	g.yaw = 0.
	for direction in [1, -1]:
		g.joy_vec = Vector2(direction, 0)
		var on_deck = true
		for i in 96:
			g.area()
			g.walk(.05)
			on_deck = on_deck and absf(g.feet.y - 4.025) < .01
		var wing = "四号教学楼" if direction > 0 else "三号教学楼"
		check(on_deck and g.area().begins_with(wing), "bridge to " + wing)
	g.feet = Vector3(20., 4.025, -36.)
	g.joy_vec = Vector2(0, -1)
	g.area()
	for i in 28:
		g.walk(.05)
	check(g.feet.z > -37.5 and g.feet.z < -36.8 and is_equal_approx(g.feet.y, 4.025), "bridge railing")
	g.feet = Vector3(20., .425, -32.)
	g.area()
	for i in 44:
		g.walk(.05)
	check(g.feet.z < -39. and is_equal_approx(g.feet.y, .425), "underpass stays on ground")
	g.go(0)
	for i in 22:
		g.joy_vec = Vector2(0, -1)
		g.walk(.1)
	check(g.feet.z >= 14.5 and g.feet.z < 16.5, "lake shoreline")
	g.go(2)
	check(g.action_id == "step", "landing prompt")
	g.interact()
	g._process(.01)
	check(g.remaining > 39. and g.ceiling.light_energy > 0., "sound-activated light")
	g.switch_end = Time.get_ticks_msec() - 1
	g._process(.01)
	check(g.remaining == 0. and g.ceiling.light_energy == 0., "light resets")
	# Find a legal position near every interactive item on its own floor.
	for a1 in g.layout.items:
		var found = false
		for r in range(1, ceili(a1[4] * 5.)):
			for k in 24:
				var x = a1[1] + .2 * r * cos(k * TAU / 24.)
				var z = a1[3] + .2 * r * sin(k * TAU / 24.)
				var cell = g.cell_at(x, z, roundi((a1[2] - g.BASE) * 10))
				if cell < 0:
					continue
				g.feet = g.coord(cell)
				g.eye.position = g.feet + Vector3.UP * g.EYES
				g.update_action()
				if g.action_id == a1[0]:
					g.interact()
					found = g.hud.panel == "note" and g.hud.note.size() == 5
					g.command("close")
					break
			if found:
				break
		check(found, "reach & inspect " + a1[0])
	for spot in [Vector3(-2.2, .425, 16.4), Vector3(98., 2.725, -.6)]:
		g.feet = spot
		g.eye.position = spot + Vector3.UP * g.EYES
		g.update_action()
		g.interact()
		check(g.seated, "sit " + str(spot))
		g.interact()
		check(not g.seated and g.feet == spot, "stand")
	for k in 3:
		g.command("time")
	check(g.time_id == 0, "all times")
	g.command("sound")
	check(g.muted, "mute")
	g.command("camera")
	check(g.hud.photo_mode, "photo mode")
	g.command("camera")
	print("Checks failed ", failed)
	quit(failed)
