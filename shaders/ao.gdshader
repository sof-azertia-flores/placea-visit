shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never;
uniform sampler2D spot;
void fragment(){
 ALBEDO=vec3(.064,.038,.095);
 ALPHA=texture(spot,UV).r*COLOR.r;
}
