extends SceneTree


# An uncut recording via Godot Movie Maker. No alternate camera or path.
func _initialize():
	call_deferred("record")


func record():
	var g = load("res://Main.tscn").instantiate()
	root.add_child(g)
	var args = OS.get_cmdline_user_args()
	var origin = int(args[0]) if args.size() > 0 else 0
	var arrival = int(args[1]) if args.size() > 1 else 1
	g.go(origin)
	g.hud.filming = true
	await create_timer(2.0).timeout
	g.walk_to(arrival)
	print(
		"Recording ", g.current, " → ", g.layout.places[arrival][1], " (", snapped(g.distance_left, .1), " m)"
	)
	if g.route_id < 0:
		await finish(g, 1)
		return
	var last = ""
	while g.route_id >= 0:
		await process_frame
		if last != g.current:
			print(
				"Frame ", Engine.get_process_frames(), " · ", g.current, " · ", ceili(g.distance_left), " m"
			)
			last = g.current
	await create_timer(2.5).timeout
	print("Arrived ", g.current)
	await finish(g, 0)


# Movie Maker mixes the last audio buffers on render frames. Stop the
# looping ambience while that driver is still running before closing the AVI.
func finish(game, status):
	game.ambience.enabled = false
	for player in game.ambience.get_children():
		player.stop()
		player.stream = null
	for frame in 4:
		await process_frame
	quit(status)
