shader_type spatial;
render_mode cull_disabled, specular_disabled, fog_disabled, ambient_light_disabled;
uniform int kind;
uniform bool baked;
uniform sampler2D shadow_mask : filter_linear, repeat_disable;
uniform sampler2D surface_tex: repeat_enable,filter_linear_mipmap;
uniform sampler2D paving: repeat_enable,filter_linear_mipmap;
uniform sampler2D plants: repeat_enable,filter_linear_mipmap;
uniform sampler2D signs: filter_linear_mipmap;
uniform sampler2D labels: filter_linear_mipmap;
uniform vec3 sun;
uniform float night;
uniform float noon;
uniform float indoors;
varying vec3 wp;
varying vec3 normal_w;
varying vec3 direct;
void vertex(){
 wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 normal_w=normalize(MODEL_NORMAL_MATRIX*NORMAL);
 if(kind>=8 && kind<=10){
  float f=sin(wp.x*1.7+wp.z*.81+TIME*1.61)+.37*sin(TIME*3.1+wp.z*2.);
  VERTEX.x+=f*(kind==9?.102:.037)*(kind==9?UV.y:(1.-UV.y));
 }
}
void fragment(){
 vec3 base=COLOR.rgb;
 float foliage=0.;
 if(kind>=8 && kind<=10){
  vec3 alpha=texture(plants,UV).xyz;
  float v=kind==8?alpha.r:(kind==9?alpha.g:alpha.b);
  if(v<.255)discard;
  base*=.525+.65*v;
  foliage=1.;
 }
 if(kind==11)foliage=1.;
 if(foliage>.0 || kind==4){
  base*=vec3(.875,.895,1.036);
  base.b+=.103;
 }
 if(kind>=1 && kind<=4){
  vec4 t=texture(surface_tex,UV);
  float t1=kind==1?t.r:(kind==2?t.g:(kind==3?t.b:t.a));
  base*=.14+1.02*t1;
 }
 if(kind>=5 && kind<=7){
  vec3 t=texture(paving,UV).rgb;
  base*=.1+1.11*(kind==5?t.r:(kind==6?t.g:t.b));
 }
 if(kind==20 || kind==21)base=texture(labels,UV).rgb;
 
 if(kind==12 || kind==13){
  base=texture(signs,UV).rgb;
  if(UV.y >= .5 && UV.y < .75 && UV.x < .25 && length(UV-vec2(.125,.625))>.125) discard;
 }
 if((kind==20 || kind==21 || kind==12 || kind==13) && !FRONT_FACING)base=vec3(.13,.31,.289);
 vec3 n=normalize(normal_w);
 vec3 viewdir=normalize(wp-CAMERA_POSITION_WORLD);
 float d=length(wp-CAMERA_POSITION_WORLD);
 float NL=max(dot(n,sun),0.);
 float up=n.y*.5+.5;
 vec3 amb=mix(vec3(.41,.425,.53),vec3(.47,.601,.721),up);
 amb=mix(amb,vec3(.48,.53,.612)+vec3(.19,.208,.213)*up,noon);
 amb=mix(amb,vec3(.116,.162,.29)+vec3(.082,.105,.13)*up,night);
 amb+=indoors*vec3(.187,.131,.066)+indoors*night*vec3(.211,.124,.045);
 amb+=vec3(.076,.025,.003)*foliage;
 vec3 local=amb*base;
 float transmitted=pow(max(0.,dot(viewdir,sun)),5.)*foliage;
 local+=vec3(.28,.167,.036)*base*transmitted*(1.-night);
 if(kind==14 || kind==15) {
  float shine=smoothstep(-.28,.6,-viewdir.y);
  local=mix(base*vec3(.86,.952,1.09),vec3(1.,.788,.562),pow(max(dot(viewdir,sun),0.),8.)*.82);
  local*=.73+.48*shine;
  local=mix(local,kind==14?vec3(.069,.13,.208):vec3(.973,.711,.35)*(.86+UV.y*.17),night);
 }
 if(kind==16) local=mix(vec3(1.15,.901,.551),base*1.04,noon);
 if(kind==13 || kind==21)local=base*(.9-.135*night);
 if(kind==17)local=base*(1.-night*.72);
 if(kind==22){
  // Shallow water: refracted floor tile joints, blue swim lines and caustics.
  vec2 p=UV;
  vec3 wave=texture(surface_tex,p*.36+vec2(.04,.027)*TIME).rgb-.5;
  vec2 q=p+.031*wave.xy+vec2(.037*cos(p.y*9.+TIME),.052*sin(p.x*6.+TIME));
  vec2 cell=abs(fract(q*5.)-.5);
  float joint=smoothstep(.445,.5,max(cell.x,cell.y));
  float lane=1.-smoothstep(.061,.104,abs(mod(q.x,2.10)-1.05));
  float caustic=pow(1.-abs(sin(q.x*3.7+q.y*6.4+TIME*.95)*cos(q.y*3.5+q.x*4.6-TIME*.735)),10.);
  float reflection=pow(1.-abs(viewdir.y),3.);
  base=mix(vec3(.137,.697,.738),vec3(.098,.422,.58),lane*.793);
  base*=1.-.223*smoothstep(6.,21.,p.y);
  local=base+vec3(.07,.106,.11)*joint+vec3(.172,.244,.232)*caustic;
  local+=vec3(.94,.961,1.)*reflection*(.48+wave.y);
  local*=1.-night*.27;
 }
 if(kind==18){
  vec2 uv=wp.xy*.4;
  if(abs(n.x)>.5)uv.x=wp.z*.4;
  local=vec3(.32,.408,.518)*(1.-.82*night);
  if(fract(uv.x)>.46 && fract(uv.y)>.61)local+=vec3(.96,.684,.282)*night*step(.61,fract(sin(dot(floor(uv),vec2(27.3,63.36)))*4322.4));
 }
 float haze=1.-exp(-max(d-4.,0.)*.0102);
 vec3 fogcol=mix(mix(vec3(.964,.728,.585),vec3(.782,.894,.948),noon),vec3(.113,.192,.335),night);
 float glint=pow(max(dot(viewdir,sun),0.),12.)*(1.-night)*(.34-.2*noon);
 local=mix(local,fogcol,haze)+vec3(1.,.71,.266)*glint*smoothstep(2.,29.,d);
 EMISSION=local;
 ALBEDO=base;
 direct=(1.-haze)*mix(mix(vec3(.96,.69,.395),vec3(.665,.602,.502),noon),vec3(.163,.186,.245),night);
 direct*=mix(.17+.83*sqrt(NL),.626,foliage);
 if(baked && max(abs(wp.x),abs(wp.z)) < 35.99 && indoors<.5 && wp.y<.56 && (kind==4 || kind==5 || kind==0)){
  vec3 shade=texture(shadow_mask,wp.xz/72.+.5).rgb;
  direct*=1.-.86*dot(shade,vec3(1.-night-noon,night,noon));
 }
 if((kind>=13 && kind<=18) || kind>=21)direct*=0.;
}
void light() {
 if(LIGHT_IS_DIRECTIONAL) {
  DIFFUSE_LIGHT+=ALBEDO*direct*ATTENUATION;
 }else{
  DIFFUSE_LIGHT+=ALBEDO*LIGHT_COLOR*ATTENUATION*(.36+.64*max(0.,dot(NORMAL,LIGHT)))*.34;
 }
}
