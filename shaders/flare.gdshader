shader_type spatial;
render_mode unshaded, blend_add,cull_disabled,depth_draw_never,fog_disabled;
uniform float strength;
uniform sampler2D mask;
void vertex(){
 VERTEX.xy*=length(MODEL_MATRIX[0].xyz);
 MODELVIEW_MATRIX=VIEW_MATRIX*mat4(INV_VIEW_MATRIX[0],INV_VIEW_MATRIX[1],INV_VIEW_MATRIX[2],MODEL_MATRIX[3]);
}
void fragment(){
 float m=texture(mask,UV).g;
 ALBEDO=vec3(1.,.52,.121);
 ALPHA=m*strength;
}
