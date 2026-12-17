use super::*;
extern "C" {
    fn dx_new() -> *mut c_void;
    fn dx_drop(p: *mut c_void);
    fn dx_newrate(p: *mut c_void, rate: f64);
    fn dx_set(p: *mut c_void, i: i32, x: i32);
    fn dx_midi(p: *mut c_void, m: *const u8);
    fn dx_render(p: *mut c_void, l: *mut f32, r: *mut f32, n: i32);
}
pub struct Voice {
    pub p: *mut c_void,
    pub last: [f64; N],
    pub program: i32,
}
impl Voice {
    pub fn new() -> Self {
        Self {
            p: unsafe { dx_new() },
            last: [-1.; N],
            program: -1,
        }
    }
    pub fn rate(&mut self, rate: f64) {
        self.program = -1;
        self.last = [-1.; N];
        unsafe { dx_newrate(self.p, rate) }
    }
    pub fn midi(&mut self, m: &[u8; 3]) {
        unsafe { dx_midi(self.p, m.as_ptr()) }
    }
    pub fn set(&mut self, i: usize, x: f64) {
        let val = SPECS[i].plain(x).round() as i32;
        match SPECS[i].key {
            "mod" => self.midi(&[176, 1, val as u8]),
            "pedal" => self.midi(&[176, 64, if val > 0 { 127 } else { 0 }]),
            "pitch" => self.midi(&[224, ((val + 8192) & 127) as u8, ((val + 8192) >> 7) as u8]),

            "random" | "bank" | "preset" => (),
            _ => unsafe { dx_set(self.p, FIELDS[i], val) },
        }
    }
    pub fn render(&mut self, l: &mut [f32], r: &mut [f32]) {
        if !l.is_empty() {
            unsafe { dx_render(self.p, l.as_mut_ptr(), r.as_mut_ptr(), l.len() as i32) }
        }
    }
}
impl Drop for Voice {
    fn drop(&mut self) {
        unsafe { dx_drop(self.p) }
    }
}
