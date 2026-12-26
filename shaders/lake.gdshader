shader_type spatial;
render_mode unshaded,cull_disabled,fog_disabled;
uniform sampler2D mirror:filter_linear,repeat_disable;
uniform sampler2D wave:repeat_enable,filter_linear_mipmap;
uniform vec3 sun;
uniform float night;
uniform float noon;
varying vec3 wp;
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
 vec3 v=normalize(wp-CAMERA_POSITION_WORLD);
 float d=length(wp-CAMERA_POSITION_WORLD);
 vec2 uv=wp.xz*.119;
 vec3 w=texture(wave,uv+vec2(.008*TIME,0.)).rgb-.5;
 vec3 q=texture(wave,uv*1.69+vec2(-TIME*.008,TIME*.014)).rgb-.5;
 float ripple=w.b+.58*q.b+.42*w.r;
 vec2 off=vec2((w.g+q.r*.43)*.012,ripple*.049)*clamp(15./d,.6,2.);
 vec3 refl=texture(mirror,vec2(SCREEN_UV.x,1.-SCREEN_UV.y)+off).rgb;
 float depth=clamp((1.-length(wp.xz/vec2(18.,14.)))*6.,0.,1.);
 vec3 lake=mix(vec3(.23,.527,.479),vec3(.082,.399,.44),depth);
 lake=mix(lake,vec3(.027,.117,.153),night);
 float fresnel=clamp(.92+v.y*.87,.2,.84);
 vec3 c=mix(lake,refl*vec3(.942,.962,.981),fresnel);
 float k=distance(normalize(v.xz+vec2(.0001)),normalize(sun.xz));
 float spread=k*(.95+.21*w.g);
 float axis=exp(-spread*6.);
 float path=exp(-abs(v.y+sun.y)*3.7);
 float glitter=smoothstep(.37,.43,ripple*.85+q.r*.29+.25*axis);
 vec3 light=mix(vec3(1.,.673,.262),vec3(.53,.758,.98),night);
 c+=vec3(.048,.059,.057)*ripple+light*axis*path*(.354+1.88*glitter);
 c+=glitter*(.125+.155*depth)*(1.-night);
 c=mix(c,vec3(.762,.872,.679),.367*(1.-smoothstep(.0,.051,depth+ripple*.018))*(1.-night));
 ALBEDO=c;
}
