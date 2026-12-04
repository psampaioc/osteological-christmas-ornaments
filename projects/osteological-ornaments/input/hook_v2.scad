// 3D Printing Lab - open ring with one terminal extended into a vertical mounting pin.
// XY = ring plane; Z = thickness. Place flat for test printing.
// Local Y=0 represents the surface of the target bone. Pin overlaps to Y=-3.
// Use as a positive volume and boolean-union with the bone AFTER scaling.
$fn=64;
R=8;
wall=3.2;
thickness=3.2;
gap_angle=55;
center_y=13;
pin_width=3.6;
pin_embed=3;
coupon=false;
module stroke(p,q,d){ hull(){translate(p) circle(d=d);translate(q) circle(d=d);} }
function ringpt(a)=[R*cos(a),center_y+R*sin(a)];
module ring2d(){
  start=270+gap_angle; end=630; n=100;
  union(){
    for(i=[0:n-1]) stroke(ringpt(start+(end-start)*i/n),ringpt(start+(end-start)*(i+1)/n),wall);
    stroke([0,-pin_embed+pin_width/2],[0,center_y-R],pin_width);
    if(coupon) translate([-6,-5]) square([12,5]);
  }
}
linear_extrude(height=thickness) ring2d();
