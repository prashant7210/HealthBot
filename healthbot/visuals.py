"""Turns the summary's key points (state["visual"]) into a text overview.

text_tree() draws them as a tree for print() in the terminal / notebook.
Pure Python, no UI code, so it is easy to test and reuse.
"""

# One icon per section of the overview
SECTION_ICONS = {
    "What it is": "💡",
    "Causes & risks": "⚠️",
    "Symptoms": "🤒",
    "Treatment": "💊",
    "Self-care": "🏃",
    "See a doctor if": "🩺",
}
DEFAULT_ICON = "📌"


def text_tree(visual: dict) -> str:
    """Plain-text overview, e.g.

    🗺️  Asthma at a glance
    ├── 🤒 Symptoms
    │   ├── Coughing
    │   └── Wheezing
    └── 💊 Treatment
        └── Inhalers
    """
    out = [f"🗺️  {visual['topic'].title()} at a glance"]
    sections = visual["sections"]
    for i, section in enumerate(sections):
        last = i == len(sections) - 1
        icon = SECTION_ICONS.get(section["title"], DEFAULT_ICON)
        out.append(f"{'└──' if last else '├──'} {icon} {section['title']}")
        for j, point in enumerate(section["points"]):
            branch = "    " if last else "│   "
            out.append(f"{branch}{'└──' if j == len(section['points']) - 1 else '├──'} {point}")
    return "\n".join(out)
