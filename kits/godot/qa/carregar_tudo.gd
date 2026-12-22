extends SceneTree
## Carrega todos os scripts, shaders e cenas de res:// e lista o que não abre.


func _initialize() -> void:
	var ruins: Array[String] = []
	var total := 0
	for caminho in listar("res://"):
		total += 1
		var r := ResourceLoader.load(caminho)
		if r == null or (r is GDScript and not r.can_instantiate() and not r.is_abstract()):
			ruins.append(caminho)
	for c in ruins:
		print("NAO_ABRE ", c)
	print("CARREGADOS %d FALHAS %d" % [total, ruins.size()])
	quit(1 if ruins.size() else 0)


func listar(pasta: String) -> Array[String]:
	var r: Array[String] = []
	for d in DirAccess.get_directories_at(pasta):
		if not d.begins_with(".") and d != "addons":
			r.append_array(listar(pasta.path_join(d)))
	for f in DirAccess.get_files_at(pasta):
		if f.get_extension() in ["gd", "tscn", "gdshader"]:
			r.append(pasta.path_join(f))
	return r
