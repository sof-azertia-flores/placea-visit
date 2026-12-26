extends Node
# Original ambience loops, layered by proximity to the pool and by time of day.
const SHOES = [preload("res://art/step1.wav"), preload("res://art/step2.wav"), preload("res://art/step3.wav")]
const METAL = preload("res://art/clank.wav")
var shore
var dusk
var pool
var effects = []
var silent = false
var step_phase = .57
var foot_index = 0
var channel = 0
var enabled = false


func make_player(stream = null):
	var p = AudioStreamPlayer.new()
	add_child(p)
	if stream:
		p.stream = stream
		p.stream.loop = true
		p.volume_db = -60.
		if enabled:
			p.play()
	return p


func _ready():
	enabled = AudioServer.get_driver_name() != "Dummy" or OS.has_feature("movie")
	shore = make_player(preload("res://art/lake.ogg"))
	dusk = make_player(preload("res://art/dusk.ogg"))
	pool = make_player(preload("res://art/pool.ogg"))
	for i in 4:
		effects.append(make_player())


func mute(state):
	silent = state
	for p in [shore, dusk, pool]:
		p.stream_paused = silent
	if silent:
		for p in effects:
			p.stop()


func one_shot(sample, db, pitch = 1.):
	if not enabled or silent:
		return
	var p = effects[channel]
	channel = (channel + 1) % effects.size()
	p.stream = sample
	p.volume_db = db
	p.pitch_scale = pitch
	p.play()


func update(dt, night, indoors, here, delta_pos, location):
	if not enabled or silent:
		return
	var pool_room = location.begins_with("游泳馆")
	var mix = 1. - exp(-dt * 2.7)
	var far = clampf((Vector2(here.x, here.z).length() - 24.) / 37., 0., 1.)
	shore.volume_db = lerpf(
		shore.volume_db,
		(-36. if pool_room else -20. if indoors else -6. - far * 8.) - float(night) * 12.,
		mix
	)
	dusk.volume_db = lerpf(dusk.volume_db, (-21. if indoors else -8.) if night else -64., mix)
	var edge = Vector2(here.x, here.z).distance_to(
		Vector2(clampf(here.x, 43.7, 54.3), clampf(here.z, 43., 73.))
	)
	var db = -6. if pool_room else clampf(-23. - edge * 3., -64., -23.)
	pool.volume_db = lerpf(pool.volume_db, db, mix)
	var moved = delta_pos.length()
	if moved < .002 or moved > 1.:
		return
	var steps = absf(delta_pos.y) > .002
	step_phase += moved / (1.015 if steps else 1.478)
	if step_phase >= 1.:
		step_phase = fmod(step_phase, 1.)
		var level = -13. if steps else -16. if indoors else -20.
		one_shot(SHOES[foot_index % 3], level, 1. - .048 * (foot_index % 2) + .026 * (foot_index % 3))
		foot_index += 1


func stomp():
	one_shot(SHOES[2], -5., .705)


func tap():
	one_shot(METAL, -7., 1.11)


func _exit_tree():
	for p in get_children():
		p.stop()
		p.stream = null
