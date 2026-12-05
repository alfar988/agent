//! Roblox Studio Mobile's name, and the few pieces of branding the UI draws.

use crate::theme;
use egui::{Align2, Color32, FontId, Pos2, Rect, Response, Sense, Ui, Vec2};

/// The product's name, as window titles, the Home screen and the About
/// window say it. (Crate names, folders and log tags stay `rustudio`.)
pub const APP_NAME: &str = "Roblox Studio Mobile";
/// Who makes this build.
pub const APP_DEVELOPER: &str = "alfar988";
/// "by alfar988", the small line under the name.
pub const APP_BYLINE: &str = "by alfar988";
/// One line under the name on the Home banner.
pub const APP_TAGLINE: &str = "Build and test Roblox experiences on your phone or tablet";

/// The banner's gradient: deep violet on the left, blue on the right.
const HERO_LEFT: Color32 = Color32::from_rgb(98, 70, 232);
const HERO_RIGHT: Color32 = Color32::from_rgb(22, 128, 214);

/// The Home screen's banner: a violet-to-blue gradient with two soft circles,
/// the title in white and a line under it. It takes the width that is left.
pub fn hero(ui: &mut Ui, title: &str, subtitle: &str) -> Response {
    let (rect, response) = ui.allocate_exact_size(Vec2::new(ui.available_width(), 60.0), Sense::hover());
    if !ui.is_rect_visible(rect) {
        return response;
    }
    let painter = ui.painter_at(rect);
    gradient_rounded_rect(&painter, rect, 14.0, HERO_LEFT, HERO_RIGHT);
    // Two overlapping translucent circles on the right, inside the rounded corners.
    let mid = rect.center().y;
    painter.circle_filled(Pos2::new(rect.max.x - 64.0, mid), 26.0, Color32::from_white_alpha(22));
    painter.circle_filled(Pos2::new(rect.max.x - 100.0, mid + 8.0), 15.0, Color32::from_white_alpha(18));
    let left = rect.min.x + 18.0;
    painter.text(Pos2::new(left, mid - 10.0), Align2::LEFT_CENTER, title, FontId::proportional(20.0), Color32::WHITE);
    painter.text(Pos2::new(left, mid + 12.0), Align2::LEFT_CENTER, subtitle, FontId::proportional(12.0), Color32::from_white_alpha(215));
    response
}

/// A rounded rectangle filled with a left-to-right gradient: a triangle fan
/// from the centre over the outline, each vertex coloured by its x.
fn gradient_rounded_rect(painter: &egui::Painter, rect: Rect, radius: f32, left: Color32, right: Color32) {
    use std::f32::consts::{FRAC_PI_2, PI};
    let r = radius.min(rect.height() / 2.0).min(rect.width() / 2.0).max(0.0);
    const STEPS: usize = 8;
    // Each corner's arc: centre, then the angles it runs through (clockwise on
    // screen, starting at the top-left corner's left edge).
    let corners = [
        (Pos2::new(rect.min.x + r, rect.min.y + r), PI, PI + FRAC_PI_2),
        (Pos2::new(rect.max.x - r, rect.min.y + r), PI + FRAC_PI_2, 2.0 * PI),
        (Pos2::new(rect.max.x - r, rect.max.y - r), 0.0, FRAC_PI_2),
        (Pos2::new(rect.min.x + r, rect.max.y - r), FRAC_PI_2, PI),
    ];
    let mut outline: Vec<Pos2> = Vec::with_capacity(4 * (STEPS + 1));
    for (centre, from, to) in corners {
        for i in 0..=STEPS {
            let a = from + (to - from) * i as f32 / STEPS as f32;
            outline.push(Pos2::new(centre.x + r * a.cos(), centre.y + r * a.sin()));
        }
    }
    let width = rect.width().max(1.0);
    let colour_at = |x: f32| left.lerp_to_gamma(right, ((x - rect.min.x) / width).clamp(0.0, 1.0));
    let mut mesh = egui::epaint::Mesh::default();
    let centre = rect.center();
    mesh.colored_vertex(centre, colour_at(centre.x));
    for p in &outline {
        mesh.colored_vertex(*p, colour_at(p.x));
    }
    let n = outline.len() as u32;
    for i in 0..n {
        mesh.add_triangle(0, 1 + i, 1 + (i + 1) % n);
    }
    painter.add(egui::Shape::mesh(mesh));
}

/// The text of a small chip ("by alfar988", a version): dim, small.
pub fn byline_text() -> egui::RichText {
    egui::RichText::new(APP_BYLINE).size(10.5).color(theme::TEXT_DIM)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_banner_takes_the_width_it_is_given() {
        let ctx = egui::Context::default();
        theme::apply(&ctx);
        let mut seen = None;
        let input = egui::RawInput {
            screen_rect: Some(Rect::from_min_size(Pos2::ZERO, Vec2::new(500.0, 300.0))),
            ..Default::default()
        };
        let mut output = ctx.run_ui(input, |ui| {
            let response = hero(ui, APP_NAME, APP_TAGLINE);
            seen = Some(response.rect);
        });
        output.textures_delta.clear();
        let rect = seen.expect("the frame ran");
        assert_eq!(rect.height(), 60.0);
        assert!(rect.width() > 400.0, "width {}", rect.width());
    }

    #[test]
    fn the_name_and_developer_are_the_ones_asked_for() {
        assert_eq!(APP_NAME, "Roblox Studio Mobile");
        assert_eq!(APP_DEVELOPER, "alfar988");
    }
}
