extends SceneTree


# Pack one scene per campus district. Files share world coordinates and are
# referenced directly by Campus.tscn, so no district needs a runtime loader.
func district(part):
	if part == "ResidenceRoom4":
		return "Dorm512"
	if part == "LibraryRoom2":
		return "EngineeringStacks"
	if part == "LibraryRoom4":
		return "RoofGarden"
	if part == "StudioRoom2":
		return "DesignClass"
	if part == "SouthGarden":
		return part
	for building in ["Library", "Residence", "Studio", "Club", "Dining", "Third", "Fourth"]:
		if part.begins_with(building):
			return building
	if part in ["Grove", "Furniture"]:
		return "Lakeside"
	if part in ["Lilies", "Banks"]:
		return "Lake"
	if part in ["Clock", "Clinic", "Shortcut"]:
		return "WestWalk"
	if part in ["Skyline", "Perimeter"]:
		return "Horizon"
	if part in ["Oval", "EastStand", "SportsGrove"]:
		return "Stadium"
	if part in ["GymRoom", "SeventhWalk", "PoolRoom"]:
		return "SportsHalls"
	if part in ["Skywalk", "LectureCourt"]:
		return "Walkway"
	return "Avenues"


func _initialize():
	for dest in OS.get_cmdline_user_args():
		var file = FileAccess.open("res://tools/" + dest + ".bin", FileAccess.READ)
		if not file:
			push_error("Generate tools/" + dest + ".bin before baking")
			quit(1)
			return
		var roots = {}
		while file.get_position() < file.get_length():
			var parts = file.get_buffer(file.get_32()).get_string_from_ascii().split("__")
			var area = district(parts[0]) if dest == "campus" else dest
			if not roots.has(area):
				roots[area] = Node3D.new()
				roots[area].name = area
			var root = roots[area]
			if not root.has_node(parts[0]):
				var sub = Node3D.new()
				sub.name = parts[0]
				root.add_child(sub)
				sub.owner = root
			var mesh = ArrayMesh.new()
			var arr = []
			arr.resize(Mesh.ARRAY_MAX)
			arr[Mesh.ARRAY_VERTEX] = file.get_buffer(file.get_32()).to_vector3_array()
			arr[Mesh.ARRAY_NORMAL] = file.get_buffer(file.get_32()).to_vector3_array()
			arr[Mesh.ARRAY_TEX_UV] = file.get_buffer(file.get_32()).to_vector2_array()
			arr[Mesh.ARRAY_COLOR] = file.get_buffer(file.get_32()).to_color_array()
			arr[Mesh.ARRAY_INDEX] = file.get_buffer(file.get_32()).to_int32_array()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
			var node = MeshInstance3D.new()
			node.mesh = mesh
			node.name = parts[1]
			var mat = StandardMaterial3D.new()
			mat.vertex_color_use_as_albedo = true
			mat.cull_mode = BaseMaterial3D.CULL_DISABLED
			node.material_override = mat
			root.get_node(parts[0]).add_child(node)
			node.owner = root
		var campus = dest == "campus"
		var folder = "res://scenes/blocks/" if campus else "res://scenes/"
		DirAccess.make_dir_recursive_absolute(folder)
		var header = "[gd_scene load_steps=%s format=3]\n\n" % (roots.size() + 1)
		var nodes = '\n[node name="Campus" type="Node3D"]\n'
		for area in roots:
			var packed = PackedScene.new()
			var path = folder + area + ".scn"
			if (
				packed.pack(roots[area]) != OK
				or ResourceSaver.save(packed, path, ResourceSaver.FLAG_COMPRESS) != OK
			):
				push_error("Could not write " + path)
				quit(1)
				return
			roots[area].free()
			header += '[ext_resource type="PackedScene" path="%s" id="%s"]\n' % [path, area]
			nodes += '\n[node name="%s" parent="." instance=ExtResource("%s")]\n' % [area, area]
		if campus:
			var main = FileAccess.open("res://scenes/Campus.tscn", FileAccess.WRITE)
			main.store_string(header + nodes)
			main.close()
		print("Baked ", dest, " → ", roots.size(), " block(s)")
	quit()
