// =====================================================================
//  "Breathing Stone" case  -  2-part snap-fit enclosure
//  For: LiPo pouch cell (~103450: 50 x 34 x 10 mm) + small perfboard
//       + WS2812 strip (5 LEDs, in silicone sleeve) clipped into a
//       light-bar channel in the lid ("channel" mode, default), or floating
//       under a fully thin lid ("float" mode)
//       + 10 mm coin vibration motor on the base floor, under the PCB
//       + main PCB (pcb/breather.kicad_pcb) on 4 corner posts.
//
//  Render one part at a time:
//     openscad -D 'part="base"' -o base.stl breathing_case.scad
//     openscad -D 'part="lid"'  -o lid.stl  breathing_case.scad
//  part = "base" | "lid" | "both" (preview, lid floated above base)
//
//  All dimensions in mm. Measure your parts and tweak the block below.
// =====================================================================

part = "lid"; // or base or both

// ---------- things you will most likely edit ----------
batt          = [50, 34, 10];   // battery L x W x H (measure yours!)

// Main PCB (pcb/breather.kicad_pcb). It sits in the electronics bay on 4 corner
// posts, its USB/switch edge flush against the -y long wall.
pcb           = [53, 36, 1.6];  // board L x W x thickness
pcb_standoff  = 4;              // board underside above the floor (motor fits beneath)
pcb_gap_x     = 0.5;            // gap between battery divider and the board
pcb_end_gap   = 0.8;            // gap at the far end; post_d (3) is added on top, so 3.8 total,
                                // which the board's r=3 corners need to clear the case's r=6.8 ones
elec_bay_len  = pcb_gap_x + pcb[0] + pcb_end_gap;   // length of electronics bay
inner_h       = 16;             // usable depth of base cavity
strip_w       = 12.5;           // LED strip sleeve width
strip_h       = 4.5;            // LED strip sleeve thickness
lid_clear     = 12;             // headroom inside lid above base rim
led_mode      = "channel";      // "channel": strip set into a light-bar channel in the lid
                                // "float"  : strip floats on base cradles, whole lid glows
strip_len     = 85;             // LED strip sleeve length (5 LEDs @ 60/m ~ 83-85)
diffuse_gap   = 4;              // channel mode: LED face -> skin distance (bigger = smoother bar)
skin_t        = 0.8;            // channel mode: thickness of glowing stripe
lid_top_t     = (led_mode == "channel") ? 2.4 : 0.8;  // lid top (thick = stays darker)
ripples       = (led_mode == "float");  // "breath ripple" ribs inside lid

// Slots in the -y wall, positioned from the PCB layout (board coords, mm from its
// top-left; the USB/switch edge is the board's bottom edge).
usb_pcb_x = 9.5;    // USB-C centre: middle of the TP4056 module
sw_pcb_x  = 42.5;   // switch lever centre (travel 40.5..44.5)
usb_w = 10.5; usb_h = 5;   usb_z = pcb_standoff + pcb[2] + 3.8;  // z above floor: foam tape + module PCB + half the USB-C shell
sw_w  = 9;    sw_h  = 4.2; sw_z  = pcb_standoff + pcb[2] + 2.0;  // lever centre ~2 mm above the PCB
usb_recess = [13.5, 7.5, 1.4];   // outside pocket round the USB-C slot so a cable's overmold
                                 // gets close enough to seat fully (w, h, depth into the wall)

motor_ring   = true;      // locating ring for the coin motor on the base floor
motor_d      = 10;        // coin motor diameter
motor_ring_h = 1.2;       // ring height (motor is glued inside it)
motor_pcb    = [9.5, 21.5]; // ring centre in PCB coords: under the TP4056 module,
                            // where the board's underside has no pins

// ---------- structure ----------
floor_t   = 1.6;
wall_t    = 2.2;    // base wall
lid_wall  = 1.2;    // lid side wall
corner_r  = 9;      // plan-view corner radius
fit_clear = 0.2;    // gap between lid wall and base collar
collar_h  = 5;      // snap collar height above base rim
collar_t  = 1.0;
bead      = 0.45;   // snap bead height (increase for tighter snap)
lid_chamf = 3;      // 45deg chamfer on lid top edge (prints cleanly upside down)
post_d    = 3;      // depth of LED cradle posts from end walls
$fn = 64;

// ---------- derived ----------
in_L  = post_d + batt[0] + 2 + 1.2 + elec_bay_len + post_d;
in_W  = max(batt[1] + 4, strip_w + 10, pcb[1] + 2);
out_L = in_L + 2*wall_t;
out_W = in_W + 2*wall_t;
base_h = floor_t + inner_h;
lid_h  = lid_clear + lid_top_t;
divider_x = -in_L/2 + post_d + batt[0] + 2;   // battery bay / electronics bay split
pcb_x0    = divider_x + 1.2 + pcb_gap_x;      // case x of the board's left edge
function pcb2case(b) = [pcb_x0 + b[0], -in_W/2 + pcb[1] - b[1]];   // board (x,y) -> case (x,y)

module rr(L, W, r) {               // rounded rectangle, centered
    rr_ = min(r, min(L, W)/2 - 0.01);
    offset(r = rr_) square([L - 2*rr_, W - 2*rr_], center = true);
}

// ================= BASE =================
module base() {
    difference() {
        union() {
            // shell with tiny bottom chamfer (kills elephant's foot)
            hull() {
                translate([0,0,0.6]) linear_extrude(base_h - 0.6) rr(out_L, out_W, corner_r);
                linear_extrude(0.6) offset(-0.6) rr(out_L, out_W, corner_r);
            }
            // snap collar
            translate([0,0,base_h - 0.01])
            linear_extrude(collar_h)
                difference() {
                    offset(-(lid_wall + fit_clear)) rr(out_L, out_W, corner_r);
                    offset(-(lid_wall + fit_clear + collar_t)) rr(out_L, out_W, corner_r);
                }
        }
        // cavity (open through collar)
        translate([0,0,floor_t]) linear_extrude(inner_h + collar_h + 1)
            offset(-wall_t) rr(out_L, out_W, corner_r);
        // snap grooves on long sides of collar
        for (s = [-1, 1])
            translate([0, s*(out_W/2 - lid_wall - fit_clear), base_h + collar_h/2])
                rotate([0, 90, 0])
                    linear_extrude(in_L*0.6, center = true)
                        polygon([[-1.0, 0], [0, -s*bead*1.3], [1.0, 0], [1.0, s*1], [-1.0, s*1]]);
        // USB + switch slots in the -Y long wall, lined up with the PCB
        translate([pcb_x0 + usb_pcb_x, -out_W/2, floor_t + usb_z]) slot(usb_w, usb_h);
        translate([pcb_x0 + usb_pcb_x, -out_W/2, floor_t + usb_z])
            slot(usb_recess[0], usb_recess[1], usb_recess[2]*2);       // outside recess
        translate([pcb_x0 + sw_pcb_x,  -out_W/2, floor_t + sw_z])  slot(sw_w,  sw_h);
        // pry notch on short end of collar
        translate([out_L/2 - lid_wall - fit_clear - collar_t/2, 0, base_h + collar_h])
            cube([3, 8, 3], center = true);
    }

    // battery/electronics divider (wire notch in middle)
    difference() {
        translate([divider_x, -in_W/2, floor_t - 0.01]) cube([1.2, in_W, 8]);
        translate([divider_x - 1, -5, floor_t + 3]) cube([4, 10, 10]);
    }
    // coin motor locating ring on the floor (glue the motor flat inside it)
    if (motor_ring) motor_ring();

    // PCB support posts at the board corners (clear of pins on the underside)
    for (b = [[1.1, 1.1], [1.1, pcb[1] - 1.5], [pcb[0] - 2.5, 3.0], [pcb[0] - 2.5, pcb[1] - 3.0]]) {
        c = pcb2case(b);
        translate([c[0] - 1, c[1] - 1, floor_t - 0.01]) cube([2, 2, pcb_standoff + 0.01]);
    }

    // battery side stops
    for (s = [-1, 1])
        translate([-in_L/2 + post_d + batt[0]/2 + 1, s*(batt[1]/2 + 1.4), floor_t + 2.5 - 0.01])
            cube([20, 1.2, 5], center = true);

    // LED strip cradles on both end walls (float mode only)
    strip_z = base_h + 1;
    if (led_mode == "float")
    for (s = [-1, 1])
        translate([s*(in_L/2 - post_d/2 + 0.01), 0, 0])
        difference() {
            translate([-post_d/2, -(strip_w/2 + 1.6), floor_t - 0.01])
                cube([post_d, strip_w + 3.2, strip_z - floor_t + strip_h*0.75]);
            translate([-post_d, -strip_w/2, strip_z]) cube([post_d*2, strip_w, 20]);
        }
}

module motor_ring() {
    c = pcb2case(motor_pcb);
    translate([c[0], c[1], floor_t - 0.01])
    difference() {
        cylinder(d = motor_d + 0.4 + 2*1.0, h = motor_ring_h + 0.01);
        translate([0, 0, -1]) cylinder(d = motor_d + 0.4, h = motor_ring_h + 2);
        // wire exit toward +x (the motor pads are at the far end of the board)
        translate([0, -1.75, -1]) cube([motor_d, 3.5, motor_ring_h + 2]);
    }
}

module slot(w, h, depth = wall_t*3) {   // rounded slot through (or into) the -y wall
    rotate([90, 0, 0])
    hull() for (dx = [-(w - h)/2, (w - h)/2])
        translate([dx, 0, 0]) cylinder(d = h, h = depth, center = true);
}

// ================= LID (modelled upright: open edge at z=0) =================
module lid_solid(L, W, r, H, ch) {
    hull() {
        linear_extrude(H - ch) rr(L, W, r);
        translate([0,0,H - 0.01]) linear_extrude(0.01) offset(-ch) rr(L, W, r);
    }
}

module lid() {
    iL = out_L - 2*lid_wall;  iW = out_W - 2*lid_wall;  ir = corner_r - lid_wall;
    difference() {
        lid_solid(out_L, out_W, corner_r, lid_h, lid_chamf);
        translate([0,0,-1]) lid_solid(iL, iW, ir, lid_h - lid_top_t + 1, lid_chamf);
        // pry notch matching base
        translate([out_L/2, 0, 0]) cube([lid_wall*4, 8, 1.6], center = true);
        // light-bar window: thin the top down to skin_t over the strip
        if (led_mode == "channel")
            translate([0, 0, lid_h - lid_top_t - 1])
                linear_extrude(lid_top_t - skin_t + 1)
                    rr(strip_len, strip_w - 2, 2);
    }
    if (led_mode == "channel") led_channel();
    // snap beads on long sides
    for (s = [-1, 1])
        translate([0, s*(out_W/2 - lid_wall), collar_h/2])
            rotate([0, 90, 0])
                linear_extrude(in_L*0.55, center = true)
                    polygon([[-0.9, 0.01*s], [0, -s*bead], [0.9, 0.01*s]]);
    // breath ripples: concentric rings on the inside of the top
    if (ripples)
        translate([0,0,lid_h - lid_top_t - 0.8 + 0.01])
        linear_extrude(0.8)
        intersection() {
            offset(-lid_chamf - 1) rr(iL, iW, ir);
            for (k = [0 : 8]) {
                d = 5 + k*4;                       // ring spacing 4 mm
                rk = max(ir - d, 3);               // keep rings rounded
                if (iW - 2*d > 4)
                difference() {
                    rr(iL - 2*d,       iW - 2*d,       rk);
                    rr(iL - 2*d - 2.0, iW - 2*d - 2.0, rk - 1);
                }
            }
        }
}

// Channel hanging from the lid ceiling. Strip slides in from below, LEDs up,
// until the sleeve edges hit the ledges -> held diffuse_gap below the skin.
module led_channel() {
    ceil_z = lid_h - lid_top_t;
    cw   = strip_w + 0.4;               // fits the sleeve
    rail = 1.2;
    rh   = diffuse_gap + strip_h + 0.8; // rail height below ceiling
    L    = strip_len + 2;
    translate([0, 0, ceil_z - rh])
    difference() {
        translate([-L/2, -(cw/2 + rail), 0]) cube([L, cw + 2*rail, rh + 0.01]);
        // sleeve pocket (from bottom up to the ledges)
        translate([-L/2 - 1, -cw/2, -1]) cube([L + 2, cw, strip_h + 0.8 + 1]);
        // narrower light shaft above the ledges
        translate([-L/2 - 1, -(strip_w - 2)/2, 0]) cube([L + 2, strip_w - 2, rh + 1]);
    }
    // small retention nubs at the rail bottoms (strip snaps past them)
    for (sy = [-1, 1]) for (x = [-L/3, 0, L/3])
        translate([x, sy*cw/2, ceil_z - rh + 0.5])
            rotate([0, 90, 0]) cylinder(r = 0.35, h = 6, center = true, $fn = 12);
}

// ================= output =================
if (part == "base") base();
else if (part == "lid") translate([0,0,lid_h]) rotate([180,0,0]) lid();   // print top-down
else {
    base();
    color("white", 0.6) translate([0,0,base_h + 15]) lid();
    // preview only: the PCB on its posts
    color("green", 0.5) translate([pcb_x0, -in_W/2, floor_t + pcb_standoff]) cube([pcb[0], pcb[1], pcb[2]]);
}

echo(str("Outer size: ", out_L, " x ", out_W, " x ", base_h + lid_h, " mm"));
