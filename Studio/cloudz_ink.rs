//! Cloudz Softworks • 2027-01-01 • EUPL-1.2
//! Alpha coverage for the locally supplied duotone spiral and publisher mark.
//! The original PNG stays in the project. These spans only describe its alpha coverage.
#![forbid(unsafe_code)]

pub const SIDE: usize = 40;
pub const INK_LIMIT: usize = SIDE * 8;

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Ink {
    pub left: f32,
    pub top: u8,
    pub width: f32,
    pub height: u8,
    pub alpha: f32,
}

/// Keep half-intensity strokes separate from the core. Convert edge coverage
/// to fractional lengths, and combine matching adjacent rows. Keep the draw bounded
/// even if a custom PNG is substituted in a future source revision.
#[must_use]
pub fn spans_at(rgba: &[[u8; 4]], side: usize) -> Vec<Ink> {
    if !(1..=SIDE).contains(&side) || rgba.len() != side * side {
        return Vec::new();
    }
    let mut spans: Vec<Ink> = Vec::with_capacity(SIDE + 8);
    for (y, row) in rgba.chunks_exact(side).enumerate() {
        let mut x = 0;
        while x < side {
            if row[x][3] < 12 {
                x += 1;
                continue;
            }
            let start = x;
            let mut peak = 0u8;
            let mut mass = 0u32;
            let mut moment = 0u32;
            while x < side && row[x][3] >= 12 {
                let a = row[x][3];
                if x > start && row[x-1][3] > 60 && a > 60
                    && (row[x-1][3] > 185) != (a > 185) {
                    break;
                }
                peak = peak.max(a);
                mass += u32::from(a);
                moment += u32::from(a) * (2 * x as u32 + 1);
                x += 1;
            }
            let width = mass as f32 / f32::from(peak);
            let center = moment as f32 / (2.0 * mass as f32);
            let left = (center - width * 0.5).clamp(start as f32, (x as f32 - width).max(start as f32));
            let alpha = f32::from(peak) / 255.0;
            if let Some(previous) = spans.iter_mut().rev().take(3).find(|r| {
                usize::from(r.top) + usize::from(r.height) == y
                    && (r.left - left).abs() < 0.025
                    && (r.width - width).abs() < 0.025
                    && (r.alpha - alpha).abs() < 0.01
            }) {
                previous.height += 1;
                continue;
            }
            if spans.len() == INK_LIMIT {
                return Vec::new();
            }
            spans.push(Ink { left, top: y as u8, width, height: 1, alpha });
        }
    }
    spans
}

#[cfg(test)]
mod tests {
    use super::*;
    fn spans(pixels: &[[u8; 4]]) -> Vec<Ink> { spans_at(pixels, SIDE) }
    #[test]
    fn two_tones_stay_distinct() {
        let dots = [[255,255,255,127],[255;4],[0;4],[0;4]];
        let result = spans_at(&dots, 2);
        assert_eq!(result.len(), 2);
        assert!((result[0].alpha - 0.498).abs() < 0.001);
        assert_eq!(result[1].alpha, 1.0);
    }
    #[test]
    fn empty_or_invalid_images_are_skipped() {
        assert!(spans(&[]).is_empty());
        assert!(spans(&[[255, 255, 255, 0]; SIDE * SIDE]).is_empty());
    }
    #[test]
    fn full_rows_merge_and_keep_their_bounds() {
        let solid = spans(&[[255; 4]; SIDE * SIDE]);
        assert_eq!(solid.len(), 1);
        assert_eq!(solid[0].height as usize, SIDE);
        assert_eq!(solid[0].left, 0.0);
        assert_eq!(solid[0].width, SIDE as f32);
    }
    #[test]
    fn clear_gap_between_clouds_stays_clear() {
        let mut image = [[0; 4]; SIDE * SIDE];
        image[6..10].fill([255; 4]);
        image[15..25].fill([255; 4]);
        let result = spans(&image);
        assert_eq!(result.len(), 2);
        assert_eq!(result[0].left + result[0].width, 10.0);
        assert_eq!(result[1].left, 15.0);
    }
    #[test]
    fn highly_fragmented_input_cannot_exceed_the_budget() {
        let mut image = [[0; 4]; SIDE * SIDE];
        for (i, pixel) in image.iter_mut().enumerate() {
            if (i % SIDE + i / SIDE) % 2 == 0 { *pixel = [255; 4]; }
        }
        assert!(spans(&image).is_empty());
    }
}
