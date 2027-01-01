//! Private desktop Settings header • Modified by Cloudz Softworks • 2027-01-01
//! Based on Sunbird 0.9.0. EUPL-1.2. Uses the existing Settings layout primitives.
#![forbid(unsafe_code)]

use std::sync::OnceLock;
use super::{Builder, POSITION_ABSOLUTE, RawDiv, gpui_px};
#[path = "cloudz_ink.rs"]
mod ink;

pub(super) const PRODUCT: &str = "Pōwehi";
const CREDIT: &str = "Modified by Cloudz Softworks";
const SPIRAL: &[u8] = include_bytes!("../../../../.private-identity/Powehi.png");
const CLOUD: &[u8] = include_bytes!("../../../../.private-identity/CloudzSoftworksIcon.png");
static PRODUCT_INK: OnceLock<Vec<ink::Ink>> = OnceLock::new();
static PUBLISHER_INK: OnceLock<Vec<ink::Ink>> = OnceLock::new();

/// The Settings image adapter fetches URLs. Keep this local mark entirely offline.
/// Decode once per process, on first opening this page, without touching the chat renderer.
fn mark(b: &Builder, publisher: bool) -> Option<RawDiv> {
    let (bytes, cache, side) = if publisher {
        (CLOUD, &PUBLISHER_INK, 18usize)
    } else {
        (SPIRAL, &PRODUCT_INK, ink::SIDE)
    };
    let parts = cache.get_or_init(|| {
        let Ok(image) = phoenix_icon::Image::from_png(bytes.to_vec(), 512) else {
            return Vec::new();
        };
        ink::spans_at(&image.rgba(phoenix_icon::Shape::Square, side as u16), side)
    });
    if parts.is_empty() {
        return None;
    }
    let mut box_ = b.raw_div();
    b.style_div(&mut box_, |s| {
        s.lengths(&s.at.size, gpui_px(side as f32));
        s.float(s.at.flex_shrink, 0.0);
        if b.theme.text[2] < 0.50 {
            s.lengths(&s.at.corner_radii, gpui_px(side as f32 * 0.25));
            s.solid_background([0.60, 0.32, 0.15, 1.0]);
        }
    });
    for p in parts {
        let mut part = b.raw_div();
        b.style_div(&mut part, |s| {
            s.set(s.at.position, POSITION_ABSOLUTE);
            s.length(s.at.inset[0], gpui_px(f32::from(p.top)));
            s.length(s.at.inset[3], gpui_px(p.left));
            s.length(s.at.size[0], gpui_px(p.width));
            s.length(s.at.size[1], gpui_px(f32::from(p.height)));
            s.solid_background([0.0, 0.0, 1.0, p.alpha]);
        });
        box_ = b.push_div(box_, part);
    }
    Some(box_)
}

/// Preserve the live version and plugin counts on every page, including the
/// fallback text path. The private credit belongs with the product title.
pub(super) fn identity(b: &Builder, counts: &str) -> RawDiv {
    let mut group = b.h_row(12.0, false);
    if let Some(icon) = mark(b, false) {
        group = b.push_div(group, icon);
    }
    let mut lines = b.v_stack(1.0);
    if let (Some(title), Some(credit), Some(status)) = (
        b.text_line_weighted(PRODUCT, b.theme.text, 22.0, Some(600.0)),
        b.text_line(CREDIT, b.theme.text, 13.0),
        b.text_line(counts, b.theme.muted, 13.0),
    ) {
        lines = b.push_div(lines, title);
        let mut byline = b.h_row(5.0, false);
        if let Some(icon) = mark(b, true) {
            byline = b.push_div(byline, icon);
        }
        byline = b.push_div(byline, credit);
        lines = b.push_div(lines, byline);
        lines = b.push_div(lines, status);
    } else {
        let details = format!("{CREDIT}\n{counts}");
        lines = b.push_div(lines, b.text_block(PRODUCT, &details));
    }
    b.push_div(group, lines)
}

pub(super) fn about(b: &Builder, release: &str) -> RawDiv {
    let row = b.card(8.0, 16.0, 8.0, 0.20);
    let info = format!("{CREDIT}\nBased on Sunbird {release} · EUPL 1.2");
    b.push_div(row, b.text_block("Pōwehi · Private desktop edition", &info))
}
