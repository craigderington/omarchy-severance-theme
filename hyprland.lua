-- The Other Side: comic gutters, a vertical elevator cut, a brief afterimage.
-- Pure theme surface. No window rules, layout changes, input or processes.
local active = { colors = { "rgb(87b7c5)", "rgb(e7e2d3)" }, angle = 90 }
hl.config({
  general = { gaps_in = 6, gaps_out = 12, border_size = 2,
    col = { active_border = active, inactive_border = "rgba(53676d88)" } },
  group = { col = { border_active = active, border_inactive = "rgba(53676d88)" } },
  decoration = { rounding = 1, dim_inactive = true, dim_strength = 0.14,
    blur = { enabled = true, size = 4, passes = 2, noise = 0.018, contrast = 1.02, brightness = 0.90 },
    shadow = { enabled = true, range = 18, render_power = 3, color = "rgba(020709bb)" } },
})
hl.curve("severanceCut", { type = "bezier", points = { { 0.16, 1.00 }, { 0.30, 1.00 } } })
hl.curve("severanceSeam", { type = "bezier", points = { { 0.22, 0.80 }, { 0.20, 1.00 } } })
hl.animation({ leaf = "windowsIn", enabled = true, speed = 2.8, bezier = "severanceCut", style = "slide top" })
hl.animation({ leaf = "windowsOut", enabled = true, speed = 1.8, bezier = "severanceCut", style = "slide bottom" })
hl.animation({ leaf = "windowsMove", enabled = true, speed = 3.2, bezier = "severanceSeam" })
hl.animation({ leaf = "fadeIn", enabled = true, speed = 2.2, bezier = "severanceCut" })
hl.animation({ leaf = "fadeOut", enabled = true, speed = 1.5, bezier = "severanceCut" })
hl.animation({ leaf = "border", enabled = true, speed = 2.2, bezier = "severanceCut" })
hl.animation({ leaf = "borderangle", enabled = false })
hl.animation({ leaf = "layersIn", enabled = true, speed = 2.2, bezier = "severanceCut", style = "fade" })
hl.animation({ leaf = "layersOut", enabled = true, speed = 1.5, bezier = "severanceCut", style = "fade" })
hl.animation({ leaf = "workspaces", enabled = true, speed = 3.8, bezier = "severanceSeam", style = "slidevert" })
hl.animation({ leaf = "specialWorkspace", enabled = true, speed = 3.0, bezier = "severanceCut", style = "slidefadevert 12%" })
-- Never force animations.enabled: Omarchy's animation toggle stays authoritative.
