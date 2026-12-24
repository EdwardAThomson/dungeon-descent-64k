# More depth for the mage and monsters

**Try softer lighting on animated boxes first.** The change cost 17 ZIP bytes in a full build of `84a8e16`. It left 608 bytes under the 13,312-byte limit. The largest improvement appears on the mage's hand, which occupies the foreground throughout a run. Treat this as a candidate for playtesting. These experiments leave the game source untouched.

The daily build already has bevelled masonry, vaulted corridors, a framed exit and moving spell lights. The remaining contrast with .kkrieger is easiest to see when a light moves over an object. A highlight that travels across a surface suggests volume. Here broad, uniformly lit faces often make a limb look like a plank. The experiments below ask how much of that volume can come from the normals and geometry already being sent to WebGL.

## Matched views

| Current build | Softer normals and highlights |
| --- | --- |
| [![Ghoul and flat-lit hand](images/render-control.png)](images/render-control.png) | [![Shaded palm, wrist and shoulders](images/render-shape.png)](images/render-shape.png) |
| [![Guardian and flanking monsters](images/render-control-boss.png)](images/render-control-boss.png) | [![Guardian, curved shading on Watcher and ghoul](images/render-shape-boss.png)](images/render-shape-boss.png) |

Open the images at full size and compare the left Watcher's brow, the ghoul's torso and the mage's wrist. The effect changes the apparent curvature inside each silhouette. The fingers still have square ends. The exit colour and glowing irises remain legible. The square posts around the stairs also gain softer edges because they use the same box builder. Check whether that suits the architecture in motion.

## Measurements

| Isolated build | ZIP bytes | Change | Bytes left | Decision |
| --- | ---: | ---: | ---: | --- |
| Daily control | 12,687 | 0 | 625 | Reference |
| Softer box normals and stronger highlights | 12,704 | +17 | 608 | First choice |
| Floor bevel alone | 12,708 | +21 | 604 | Low priority |
| Both above | 12,708 | +21 | 604 | Only if grazing light improves in motion |
| Face-local grain and edge wear | 12,772 | +85 | 540 | Skip |

One full Roadroller optimisation per variant. Compression depends on the entire program. The identical sizes for the floor and combined builds illustrate why deltas cannot be added. Rebuild the final combination and check the actual archive against the cap.

### Softer boxes

In `box()`, keep the outward normal component at ±1. Give the two other axes components proportional to the signed corner coordinates. Rotate the resulting vector at each vertex using the existing transform. The fragment shader already normalises the interpolated vector. This keeps the 40-byte vertex stride, mesh size and number of draw calls unchanged. Increase the specular weight from 0.03 to 0.28 for coloured objects. Emissive surfaces bypass the lighting loop.

A CPU check in Node 24.22.3 timed construction of 600 rotated boxes. Median times for control and softer boxes were 1.82 and 1.89 ms during concurrent builds, then 1.24 and 1.23 ms on a quieter repeat. The variation exceeds the observed difference. These figures describe JavaScript vertex generation only. For reproduction, alternate the order of the two versions each iteration, discard 20 warmups and take 100 samples of three batches each. Reset `en` each batch and vary yaw and pitch per box.

There is one subtle risk. The light occlusion ray starts at `P.xz+Nn.xz*.03`. Tilting the vertex normals can move that point sideways by a few hundredths of a tile. Check props touching walls for abrupt darkening when strafing past a torch. If visible, try a zero offset for moving objects while retaining the geometric offset for the level.

### Floor bevel

Tilt the normal only near the existing half-tile joints, then fade the perturbation between one and four world units. This adds per-fragment arithmetic to much of the lower screen. In the [combined scene](images/render-both.png) the change to the floor is slight. Compare it with the box shading change above. Spend frame time elsewhere unless moving fireballs reveal more useful relief.

### Face-local grain

[![Surface wear trial on hand and ghoul](images/render-face.png)](images/render-face.png)

The six vertices of every box face follow a predictable order. Decode their coordinates from `gl_VertexID % 6`, interpolate a 2D varying and sample the existing noise function in that space. Grain follows animated limbs without uploading texture coordinates. This also brightens every finger edge and mottles the iris, mouth and flame. The repetition draws attention to individual boxes. It costs another interpolator and noise evaluation on coloured fragments, and depends on the precise triangle order. Reserve it for a future dedicated material such as armour.

## Reproduction and release checks

Use a separate directory per variant with a copy of `index.html` at `84a8e16`. Apply the corresponding diff below with `patch -p1`. Combine the first two for the joint experiment. From that directory run `node /absolute/path/to/dungeon-descent/build.mjs` after installing the repository's locked dependencies. Measure `wc -c < dist/game.zip`.

For the screenshots use the source harness in `tests/gameplay.py`, Chromium with SwiftShader, seed `ember` and an 800 × 450 viewport. Click to start. Run this sequence for floor 1 then 13 in a single page. The wall-clock timer can differ between captures.

```js
for (const f of [1, 13]) {
  _dbg.go('ember', f)
  _dbg.face(f === 13 ? 0 : _dbg.e().findIndex(e => e.t === 0))
  tick(2)
  document.getElementById('ban').style.display = 'none'
  // Capture the page here before moving to the next floor.
}
```

Control, softer boxes, combined and face-local variants all rendered both views without WebGL or page errors. The isolated floor variant was built only. Before release, run the packed game on an integrated GPU. Compare a moving fireball, frozen enemies, damage flashes and the guardian charge in both quality modes. Use the same camera route, viewport and pixel ratio. Reject flickering contact shadows, obscured attack cues or a repeatable increase above 10% in 95th-percentile frame time. These stills do not establish hardware frame rates.

## Exact trial edits

### Softer box normals

```diff
--- a/index.html
+++ b/index.html
@@ -81,3 +81,3 @@
 col=bx<.09?vec3(.22,.13,.07)*(.4+.9*ns(vec2(P.x*50.,P.z*2.))):uT*.45*(.4+.6*fb(P.xz*5.))*(.45+.55*smoothstep(.09,.22,bx));}}
-else col=K.rgb;
+else{col=K.rgb;w=.28;}
 if(m<3.5){vec3 li=vec3(1,.94,.84)*min(uL.x*(.25+.75*max(dot(n,vd),0.))/(1.+d*d*uL.y),1.3);
@@ -404,5 +404,5 @@
     const u=(ax+1)%3,v=(ax+2)%3,n=[0,0,0];n[ax]=sg;
-    const ny=n[1]*cb-n[2]*sb,nz=n[1]*sb+n[2]*cb;
+
     for(const[du,dv]of Q){l[ax]=sg*h[ax];l[u]=du*h[u];l[v]=dv*h[v];
-      const ly=l[1]*cb-l[2]*sb,lz=l[1]*sb+l[2]*cb;
+      n[u]=du*.56;n[v]=dv*.56;const ny=n[1]*cb-n[2]*sb,nz=n[1]*sb+n[2]*cb;const ly=l[1]*cb-l[2]*sb,lz=l[1]*sb+l[2]*cb;
       EB.set([x+l[0]*c-lz*s,y+ly,z+l[0]*s+lz*c,n[0]*c-nz*s,ny,n[0]*s+nz*c,k[0],k[1],k[2],m],en);en+=10}
```

### Floor bevel

```diff
--- a/index.html
+++ b/index.html
@@ -77,2 +77,3 @@
 col=mix(uT,vec3(.6),.6)*(.45+.7*fb(P.xz*7.))*(.6+.4*h(floor(P.xz*2.)))*mix(.3,1.,smoothstep(.015,.06,e))*mix(1.,.4,dm)
-*(.45+.55*smoothstep(0.,.02,abs(fb(P.xz*2.3+9.)-.63)));w+=dm*.9;}
+*(.45+.55*smoothstep(0.,.02,abs(fb(P.xz*2.3+9.)-.63)));w+=dm*.9;
+n.xz=sign(f-.5)*(1.-smoothstep(vec2(.01),vec2(.065),min(f,1.-f)))*.29*(1.-smoothstep(1.,4.,d));n=normalize(n);}
```

### Face-local grain

```diff
--- a/index.html
+++ b/index.html
@@ -49,4 +49,4 @@
 layout(location=0)in vec3 p;layout(location=1)in vec3 n;layout(location=2)in vec4 k;
-uniform vec4 uC;uniform float uA;out vec3 P,Nn;out vec4 K;
-void main(){P=p;Nn=n;K=k;vec3 d=p-uC.xyz;float s=sin(uC.w),c=cos(uC.w),z=d.x*s-d.z*c;
+uniform vec4 uC;uniform float uA;out vec2 B;out vec3 P,Nn;out vec4 K;
+void main(){int i=gl_VertexID%6;B=vec2(i==1||i==2||i==4?1.:-1.,i==2||i>3?1.:-1.);P=p;Nn=n;K=k;vec3 d=p-uC.xyz;float s=sin(uC.w),c=cos(uC.w),z=d.x*s-d.z*c;
 gl_Position=vec4((d.x*c+d.z*s)*1.1/uA,d.y*1.1,(z*40.05-4.)/39.95,z);}`;
@@ -54,3 +54,3 @@
 precision highp float;
-in vec3 P,Nn;in vec4 K;uniform vec4 uC;uniform vec3 uT,uF,uP[10],uQ[10],uE[8];uniform vec2 uL;uniform sampler2D uM;out vec4 o;
+in vec2 B;in vec3 P,Nn;in vec4 K;uniform vec4 uC;uniform vec3 uT,uF,uP[10],uQ[10],uE[8];uniform vec2 uL;uniform sampler2D uM;out vec4 o;
 vec2 c;
@@ -81,3 +81,3 @@
 col=bx<.09?vec3(.22,.13,.07)*(.4+.9*ns(vec2(P.x*50.,P.z*2.))):uT*.45*(.4+.6*fb(P.xz*5.))*(.45+.55*smoothstep(.09,.22,bx));}}
-else col=K.rgb;
+else{col=K.rgb;float t=max(abs(B.x),abs(B.y));col*=.68+.32*smoothstep(.58,.91,t)+.22*ns(B*8.);w=.18;}
 if(m<3.5){vec3 li=vec3(1,.94,.84)*min(uL.x*(.25+.75*max(dot(n,vd),0.))/(1.+d*d*uL.y),1.3);
```
