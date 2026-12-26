shader_type spatial;
render_mode unshaded,cull_disabled;
uniform float night;
uniform float noon;
varying float gain;
void vertex() {
 float seed=float(INSTANCE_ID);
 float f=seed*2.398;
 float t=TIME*(.71+.288*cos(f))+f;
 float p=fract(t*.052);
 vec2 center=vec2(18.9,15.5)*vec2(sin(f),cos(f));
 center+=vec2(1.48*cos(t*.81),sin(t*.92)+1.05*sin(t*.42));
 vec3 leaf=VERTEX;
 leaf.x*=sin(3.3*t);
 vec2 v=mat2(vec2(cos(t),sin(t)),vec2(-sin(t),cos(t)))*leaf.xy;
 VERTEX=vec3(center.x+v.x,7.1-6.77*p+v.y,center.y+leaf.y*sin(t*2.1));
 gain=(.94+.16*sin(f))*(1.-smoothstep(.95,1.,p))*smoothstep(.0,.06,p);
}
void fragment(){
 vec2 p=UV*2.-1.;
 if(abs(p.x)+p.y*p.y>1.) discard;
 ALBEDO=mix(vec3(1.,.735,.217),vec3(.92,.96,.235),noon)*gain*(1.-night*.75);
}
