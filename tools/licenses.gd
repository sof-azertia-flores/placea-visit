extends SceneTree


func _initialize():
	var f = FileAccess.open("res://art/LICENSE-engine.txt", FileAccess.WRITE)
	f.store_string(Engine.get_license_text() + "\n\n")
	for entry in Engine.get_copyright_info():
		f.store_line(entry.name)
		for item in entry.parts:
			f.store_line(" | ".join(item.copyright))
			f.store_line(item.license)
	f.store_line("")
	var table = Engine.get_license_info()
	for k in table:
		f.store_line(k)
		f.store_line(table[k])
	f.close()
	quit()
