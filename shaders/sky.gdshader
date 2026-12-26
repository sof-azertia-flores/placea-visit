shader_type sky;
render_mode use_debanding;
uniform sampler2D clouds : repeat_enable, filter_linear_mipmap;
uniform vec3 sun;
uniform float night;
uniform float noon;
float h21(vec2 s) {return fract(sin(dot(s,vec2(153.971, 372.735)))*4473.292);}
void sky() {
 vec3 d=EYEDIR;
 float ht=max(d.y,0.);
 float k=dot(d,sun);
 float r=length(d-sun);
 vec3 zenith=mix(vec3(.19,.525,.73),vec3(.145,.57,.885),noon);
 vec3 hor=mix(vec3(1.,.754,.54),vec3(.78,.89,.965),noon);
 hor=mix(hor,vec3(.17,.278,.44),night);
 zenith=mix(zenith,vec3(.025,.063,.17),night);
 vec3 c=mix(hor,zenith,smoothstep(.01,.596,ht));
 vec2 uv=d.xz/(ht+.062)*vec2(.134,.19);
 vec3 n=texture(clouds,uv*.56).rgb;
 float f=n.x*.79+n.y*.21+(n.z-.52)*.095;
 float g=texture(clouds,uv*.56+vec2(.002,.015)).x;
 float shape=smoothstep(.49,.553,f)*smoothstep(.015,.13,ht);
 vec3 ci=mix(vec3(1.,.893,.725),vec3(.965,.987,1.),noon);
 vec3 cs=mix(vec3(.87,.645,.599),vec3(.678,.827,.928),noon);
 vec3 cloud=mix(ci,cs,smoothstep(.38,.72,g)*smoothstep(.44,.71,f));
 c=mix(c,mix(cloud,vec3(.12,.184,.319)*(.64+f*.48),night),shape*.95);
 c+=vec3(1.,.625,.225)*pow(max(k,0.),6.)*(1.-night)*(.231-noon*.161);
 c+=vec3(1.,.575,.231)*exp(-r*12.)*(1.-night)*.9;
 c+=vec3(.39,.475,.85)*exp(-r*8.)*night*.42;
 c=mix(c,vec3(1.,.832,.641)+vec3(0.,.121,.33)*exp(-r*13.),smoothstep(.78,1.28,c.g)*(1.-noon)*(1.-night));
 c+=vec3(.252,.147,.071)*exp(-r*14.)*(1.-night);
 c=mix(c,min(c,vec3(1.,.899,.681)),(1.-noon)*(1.-night)*exp(-r*2.85));
 c=mix(c,vec3(1.33,1.18,.88),smoothstep(.045,.041,r));
 if(night>.01 && ht>.03){
  vec2 cell=vec2(atan(d.x,d.z),asin(d.y))*95.;
  float a=h21(floor(cell));
  c+=smoothstep(.974,.998,a)*smoothstep(.135,0.,length(fract(cell)-.5))*(1.-shape)*.97*night;
 }
 COLOR=c;
}
