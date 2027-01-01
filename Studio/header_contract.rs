//! Compiles the actual new source modules against a read-only record of the Settings
//! layout API. No launcher, Discord library, external network, or native hooks.
#![forbid(unsafe_code)]
extern crate self as phoenix_icon;
use std::cell::Cell;
use std::sync::atomic::{AtomicUsize,Ordering};
#[path="../Source/crates/runtime-desktop/src/gpui/cloudz.rs"]
mod cloudz;
const POSITION_ABSOLUTE:u8=1;
const EXPECTED:&str=env!("PW_TEST_PRODUCT");
static DECODES:AtomicUsize=AtomicUsize::new(0);
pub enum Shape{Square}
pub struct Image{samples:Vec<u8>,side:usize}
impl Image{
    pub fn from_png(data:Vec<u8>,_keep:u16)->Result<Self,&'static str>{
        let (file,side)=if &data[..]==include_bytes!("../Source/.private-identity/Powehi.png") {
            ("product.alpha",128)
        } else if &data[..]==include_bytes!("../Source/.private-identity/CloudzSoftworksIcon.png") {
            ("publisher.alpha",512)
        } else {return Err("unrecognized image")};
        let path=std::path::Path::new(env!("PW_QA_ALPHA")).join(file);
        let samples=std::fs::read(path).unwrap();
        assert_eq!(samples.len(),side*side);
        DECODES.fetch_add(1,Ordering::Relaxed);
        Ok(Self{samples,side})
    }
    // Independent alpha coverage reference, prepared using the original PNGs.
    // This is not a test of Sunbird's external PNG library or the GPU.
    pub fn rgba(&self,_shape:Shape,n:u16)->Vec<[u8;4]>{
        let n=usize::from(n);
        let mut out=Vec::new();
        for y in 0..n {for x in 0..n {
            let mut a:u64=0;
            let sx=x*self.side;let sy=y*self.side;
            for j in sy/n..(sy+self.side).div_ceil(n){
                for i in sx/n..(sx+self.side).div_ceil(n){
                    let w=((i+1)*n).min(sx+self.side)-(i*n).max(sx);
                    let h=((j+1)*n).min(sy+self.side)-(j*n).max(sy);
                    a+=((w*h) as u64)*u64::from(self.samples[j*self.side+i]);
                }
            }
            let total=(self.side*self.side) as u64;
            out.push([255,255,255,((a+total/2)/total) as u8]);
        }}
        out
    }
}
#[derive(Clone,Default,Debug)]
struct RawDiv {content:String,children:Vec<RawDiv>,style:Paint}
#[derive(Default,Clone,Copy,Debug)]
struct Paint{dims:[f32;6],bg:[f32;4],absolute:bool}
struct At{size:[usize;2],inset:[usize;4],corner_radii:[usize;4],flex_shrink:usize,position:usize}
struct Style{at:At,paint:Cell<Paint>}
impl Style{
    fn length(&self,i:usize,v:u64){let mut p=self.paint.get();if i<6{p.dims[i]=f32::from_bits(v as u32);}self.paint.set(p);}
    fn lengths(&self,ids:&[usize],v:u64){for &i in ids{self.length(i,v)}}
    fn float(&self,_i:usize,_n:f32){}
    fn solid_background(&self,bg:[f32;4]){let mut p=self.paint.get();p.bg=bg;self.paint.set(p)}
    fn set(&self,_i:usize,v:u8){let mut p=self.paint.get();p.absolute=v==POSITION_ABSOLUTE; self.paint.set(p)}
}
fn gpui_px(x:f32)->u64{x.to_bits().into()}
struct Theme{text:[f32;4],muted:[f32;4]}
struct Builder{theme:Theme,fallback:bool}
impl Builder{
    fn new(bright:bool,fallback:bool)->Self{
        Self{theme:Theme{text:[0.0,0.0,if bright{0.1}else{0.94},1.0],muted:[0.0,0.0,0.66,1.0]},fallback}
    }
    fn raw_div(&self)->RawDiv{RawDiv::default()}
    fn h_row(&self,_gap:f32,_spread:bool)->RawDiv{self.raw_div()}
    fn v_stack(&self,_gap:f32)->RawDiv{self.raw_div()}
    fn style_div(&self,d:&mut RawDiv,f:impl FnOnce(&Style)){
        let s=Style{at:At{size:[0,1],inset:[2,3,4,5],corner_radii:[6;4],flex_shrink:7,position:8},paint:Cell::new(Paint::default())};
        f(&s);d.style=s.paint.get();
    }
    fn push_div(&self,mut d:RawDiv,c:RawDiv)->RawDiv{d.children.push(c);d}
    fn card(&self,_g:f32,_p:f32,_r:f32,_a:f32)->RawDiv{self.raw_div()}
    fn text_line_weighted(&self,t:&str,c:[f32;4],px:f32,_w:Option<f32>)->Option<RawDiv>{self.text_line(t,c,px)}
    fn text_line(&self,t:&str,_c:[f32;4],_px:f32)->Option<RawDiv>{
       if self.fallback{return None}
       Some(RawDiv{content:t.to_string(),..Default::default()})
    }
    fn text_block(&self,t:&str,s:&str)->RawDiv{RawDiv{content:format!("{t}\n{s}"),..Default::default()}}
}
fn icon_stats(logo:&RawDiv,side:f32,bright:bool){
    assert_eq!(&logo.style.dims[0..2],&[side,side]);
    assert_eq!(logo.style.bg[3]>0.5,bright);
    let mut alpha=vec![0.0f32;(side*side) as usize];
    let mut tones=0;
    for piece in &logo.children{
        let p=piece.style;assert!(p.absolute);
        let [w,h,y,_,_,x]=p.dims;
        assert!(x>=0.0 && y>=0.0 && w>0.0 && h>0.0 && x+w<side+0.001 && y+h<=side);
        if p.bg[3]>0.35 && p.bg[3]<0.65{tones+=1;}
        for row in (y as usize)..((y+h) as usize) {
            for i in (x.floor() as usize)..(((x+w).ceil() as usize).min(side as usize)) {
                let portion=(x+w).min(i as f32+1.0)-x.max(i as f32);
                alpha[row*side as usize+i]+=portion.max(0.0)*p.bg[3];
            }
        }
    }
    assert!(!logo.children.is_empty() && logo.children.len()<=320);
    if side>20.0{assert!(tones>3);}
    let filename=if side>20.0 {"product.alpha"} else {"publisher.alpha"};
    let samples=std::fs::read(std::path::Path::new(env!("PW_QA_ALPHA")).join(filename)).unwrap();
    let img=Image{side:if side>20.0 {128}else{512},samples};
    let original=img.rgba(Shape::Square,side as u16);
    let error:f32=alpha.iter().zip(original.iter()).map(|(a,b)|(a-f32::from(b[3])/255.0).abs()).sum::<f32>()/alpha.len() as f32;
    println!("{} px | {} runs | mean absolute alpha error {:.5} | light {}",side,logo.children.len(),error,bright);
    assert!(error<0.055);
}
#[test]
fn source_header_and_accessible_fallback(){
    assert_eq!(cloudz::PRODUCT,EXPECTED);
    for bright in [false,true]{
        let b=Builder::new(bright,false);
        for summary in ["v0.9.0 · No plugins installed yet","v0.9.0 · 1 of 2 plugins on"]{
            let header=cloudz::identity(&b,summary);
            assert_eq!(header.children.len(),2);
            let lines=&header.children[1].children;
            assert_eq!(lines[0].content,EXPECTED);
            assert_eq!(lines[1].children[1].content,"Modified by Cloudz Softworks");
            assert_eq!(lines[2].content,summary);
            if summary.contains("No plugins"){
                icon_stats(&header.children[0],40.0,bright);
                icon_stats(&lines[1].children[0],18.0,bright);
            }
            let alternative=cloudz::identity(&Builder::new(bright,true),summary);
            assert_eq!(alternative.children[1].children[0].content,format!("{EXPECTED}\nModified by Cloudz Softworks\n{summary}"));
        }
        let about=cloudz::about(&b,"0.9.0");
        assert!(about.children[0].content.contains("Based on Sunbird 0.9.0 · EUPL 1.2"));
    }
    assert_eq!(DECODES.load(Ordering::Relaxed),2);
}
