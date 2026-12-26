shader_type canvas_item;
void fragment(){
 vec2 p=(UV-.5)*2.;
 float f=pow(abs(p.y),8.);
 float e=smoothstep(.54,1.75,dot(p,p));
 COLOR=vec4(.031,.085,.099,.26*e+f*(.29+.24*UV.y)+.26*(1.-smoothstep(.0,.31,UV.y))*(1.-smoothstep(.0,.31,UV.x)));
}
