//! The editor's colours and shapes: Roblox Studio Mobile's "Midnight" theme.
//!
//! A blue-black ink base (panel #0d111c, headers #121725, menu bar #151b2c,
//! fields #1c2336, active tab #242d46, dividers #2b3550), violet as the
//! accent (the Play button and every primary action, #7c5cff) and rounder
//! corners than Studio's flat squares, because a finger is less exact than a
//! mouse. What is selected or hovered in the 3D view keeps Studio's own
//! "Select Color" (0.1, 0.6, 1) and "Hover Over Color" (0.7, 0.9, 1), so a
//! selection reads the same as in Roblox Studio.

use egui::{Color32, CornerRadius, Stroke};

pub const BG: Color32 = Color32::from_rgb(13, 17, 28);
pub const PANEL: Color32 = Color32::from_rgb(13, 17, 28);
pub const PANEL_ALT: Color32 = Color32::from_rgb(28, 35, 54);
pub const PANEL_DARK: Color32 = Color32::from_rgb(18, 23, 37);
/// The menu bar.
pub const MENU_BAR: Color32 = Color32::from_rgb(21, 27, 44);
/// The selected ribbon tab / toggled tool.
pub const ACTIVE_TAB: Color32 = Color32::from_rgb(36, 45, 70);
pub const DIVIDER: Color32 = Color32::from_rgb(43, 53, 80);
pub const TEXT: Color32 = Color32::from_rgb(232, 236, 246);
pub const TEXT_DIM: Color32 = Color32::from_rgb(138, 150, 176);
/// The accent: primary buttons, links, the dock's drag handles.
pub const ACCENT: Color32 = Color32::from_rgb(124, 92, 255);
/// The accent under the pointer, and as text on a dark ground.
pub const ACCENT_SOFT: Color32 = Color32::from_rgb(172, 152, 255);
/// The accent pressed.
pub const ACCENT_PRESSED: Color32 = Color32::from_rgb(92, 66, 214);
/// The second colour of the banner's gradient.
pub const ACCENT_TEAL: Color32 = Color32::from_rgb(34, 211, 238);
pub const SELECT: Color32 = Color32::from_rgb(25, 153, 255);
pub const SELECT_BG: Color32 = Color32::from_rgb(34, 56, 112);
pub const HOVER_BG: Color32 = Color32::from_rgb(33, 41, 64);
/// 3D hover outline (Studio's "Hover Over Color").
pub const HOVER_3D: Color32 = Color32::from_rgb(179, 230, 255);
pub const WARN: Color32 = Color32::from_rgb(244, 196, 84);
pub const ERROR: Color32 = Color32::from_rgb(244, 98, 96);
pub const SUCCESS: Color32 = Color32::from_rgb(74, 214, 140);

/// Corner radius of buttons, fields and other widgets.
const WIDGET_RADIUS: u8 = 8;

pub fn apply(ctx: &egui::Context) {
    // eframe can report the system theme after app creation. Select our
    // dark style before customizing it so later frames keep using it.
    ctx.set_theme(egui::Theme::Dark);
    let mut style = (*ctx.global_style()).clone();
    let v = &mut style.visuals;
    *v = egui::Visuals::dark();
    v.panel_fill = PANEL;
    v.window_fill = PANEL_DARK;
    v.extreme_bg_color = PANEL_DARK;
    v.faint_bg_color = Color32::from_rgb(17, 22, 36);
    v.override_text_color = Some(TEXT);
    v.selection.bg_fill = SELECT_BG;
    v.selection.stroke = Stroke::new(1.0, SELECT);
    v.hyperlink_color = ACCENT_SOFT;
    v.window_corner_radius = CornerRadius::same(12);
    v.menu_corner_radius = CornerRadius::same(10);
    v.window_stroke = Stroke::new(1.0, DIVIDER);
    // Windows and menus float: a soft shadow lifts them off the panels.
    v.window_shadow = egui::Shadow { offset: [0, 6], blur: 18, spread: 0, color: Color32::from_black_alpha(120) };
    v.popup_shadow = egui::Shadow { offset: [0, 4], blur: 12, spread: 0, color: Color32::from_black_alpha(110) };
    v.widgets.noninteractive.bg_stroke = Stroke::new(1.0, DIVIDER);
    v.widgets.inactive.weak_bg_fill = PANEL_ALT;
    v.widgets.inactive.bg_fill = PANEL_ALT;
    v.widgets.inactive.bg_stroke = Stroke::new(1.0, DIVIDER);
    v.widgets.hovered.weak_bg_fill = HOVER_BG;
    v.widgets.hovered.bg_fill = HOVER_BG;
    v.widgets.hovered.bg_stroke = Stroke::new(1.0, ACCENT_SOFT.gamma_multiply(0.55));
    v.widgets.active.weak_bg_fill = ACCENT_PRESSED;
    v.widgets.active.bg_fill = ACCENT_PRESSED;
    v.widgets.active.bg_stroke = Stroke::new(1.0, ACCENT_SOFT);
    for w in [
        &mut v.widgets.noninteractive,
        &mut v.widgets.inactive,
        &mut v.widgets.hovered,
        &mut v.widgets.active,
        &mut v.widgets.open,
    ] {
        w.corner_radius = CornerRadius::same(WIDGET_RADIUS);
    }
    style.spacing.item_spacing = egui::vec2(6.0, 4.0);
    // Menus and panels appear at once (no fades): a phone's battery pays for
    // every animated frame.
    style.animation_time = 0.0;
    style.spacing.button_padding = egui::vec2(8.0, 2.0);
    // Scroll bars take their own strip beside the content, as in Studio (Qt);
    // egui's default floats them over it, covering the right edge of rows
    // (values, checkboxes, buttons) so they can't be clicked.
    style.spacing.scroll = egui::style::ScrollStyle::solid();
    ctx.set_global_style(style);
}

pub fn dock_style(style: &egui::Style) -> egui_dock::Style {
    let mut s = egui_dock::Style::from_egui(style);
    s.tab_bar.bg_fill = PANEL_DARK;
    s.tab_bar.hline_color = DIVIDER;
    s.tab_bar.height = 24.0;
    // A panel has a full-width title bar with the name centred.
    s.tab_bar.fill_tab_bar = true;
    s.tab.active.bg_fill = PANEL_DARK;
    s.tab.active.text_color = TEXT;
    s.tab.focused.bg_fill = PANEL_DARK;
    s.tab.focused.text_color = ACCENT_SOFT;
    s.tab.inactive.bg_fill = PANEL_DARK;
    s.tab.inactive.text_color = TEXT_DIM;
    s.tab.hovered.bg_fill = HOVER_BG;
    s.tab.tab_body.bg_fill = PANEL;
    s.tab.tab_body.inner_margin = egui::Margin::same(4);
    s.separator.width = 2.0;
    s.separator.color_idle = DIVIDER;
    s.separator.color_hovered = ACCENT;
    s.separator.color_dragged = SELECT;
    s.overlay.selection_color = ACCENT.gamma_multiply(0.4);
    s
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn studio_style_survives_system_theme_changes() {
        let ctx = egui::Context::default();
        apply(&ctx);

        for system_theme in [egui::Theme::Light, egui::Theme::Dark, egui::Theme::Light] {
            let input = egui::RawInput {
                system_theme: Some(system_theme),
                ..Default::default()
            };
            let mut output = ctx.run_ui(input, |ui| {
                assert_eq!(ctx.theme(), egui::Theme::Dark);
                assert!(ui.visuals().dark_mode);
                assert_eq!(ui.visuals().widgets.inactive.bg_fill, PANEL_ALT);
                assert_eq!(ui.visuals().override_text_color, Some(TEXT));
            });
            output.textures_delta.clear();
        }
    }
}
