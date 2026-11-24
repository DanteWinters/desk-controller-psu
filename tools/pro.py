import json, os
from design import PROJECT, NAME


def nc(name, clearance, track, prio):
    return {"name": name, "clearance": clearance, "track_width": track, "via_diameter": 1.8, "via_drill": 0.9,
            "microvia_diameter": 0.3, "microvia_drill": 0.1, "diff_pair_gap": 0.25, "diff_pair_width": 0.2,
            "diff_pair_via_gap": 0.25, "wire_width": 6, "bus_width": 12, "line_style": 0,
            "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)", "priority": prio}


pro = {
    "board": {"design_settings": {
        "defaults": {"copper_line_width": 0.2, "silk_line_width": 0.12},
        "rules": {"min_clearance": 0.3, "min_track_width": 0.5, "min_connection": 0.5,
                  "min_through_hole_diameter": 0.8, "min_copper_edge_clearance": 0.5,
                  "min_hole_clearance": 0.25, "min_hole_to_hole": 0.5, "min_via_diameter": 1.4,
                  "min_via_annular_width": 0.25, "min_silk_clearance": 0.0},
        "track_widths": [0.0, 0.6, 0.8, 1.0, 1.5, 2.0, 2.5],
        "via_dimensions": [{"diameter": 0.0, "drill": 0.0}, {"diameter": 1.8, "drill": 0.9}],
        "rule_severities": {"silk_overlap": "ignore", "silk_over_copper": "ignore", "silk_edge_clearance": "ignore",
                            "text_height": "ignore", "text_thickness": "ignore", "lib_footprint_mismatch": "ignore",
                            "lib_footprint_issues": "ignore"},
    }},
    "net_settings": {
        "classes": [nc("Default", 0.4, 0.6, 2147483647), nc("Power", 0.4, 1.5, 0)],
        "netclass_patterns": [{"netclass": "Power", "pattern": p} for p in ("+12V", "+5V", "GND")],
        "meta": {"version": 4},
    },
    "meta": {"filename": NAME + ".kicad_pro", "version": 3},
}
with open(os.path.join(PROJECT, NAME + ".kicad_pro"), "w") as f:
    json.dump(pro, f, indent=2)
