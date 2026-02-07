import json
from fpdf import FPDF
from .database import get_latest_roadmap
from .ui import print_success, print_error, loading_screen

def export_roadmap(cert_type=None, format="pdf"):
    roadmap_row = get_latest_roadmap(cert_type)
    if not roadmap_row:
        print_error("No roadmap found to export. Generate one first.")
        return

    roadmap = json.loads(roadmap_row['roadmap_json'])
    cert = roadmap_row['cert_type']
    filename = f"OffSec_Roadmap_{cert}_{roadmap_row['created_at'][:10]}"

    loading_screen(f"Exporting to {format.upper()}", duration=2)

    if format == "markdown":
        export_to_markdown(roadmap, cert, f"{filename}.md")
    else:
        export_to_pdf(roadmap, cert, f"{filename}.pdf")

def export_to_markdown(roadmap, cert, filename):
    with open(filename, "w") as f:
        f.write(f"# OffSec Roadmap: {cert}\n\n")
        for phase in roadmap:
            f.write(f"## Phase {phase['phase']}: {phase['name']}\n")
            f.write(f"- **Goal**: {phase['phase_goal']}\n")
            f.write(f"- **Skills**: {', '.join(phase['skills'])}\n")
            f.write(f"- **Tools**: {', '.join(phase['tools'])}\n")
            f.write(f"- **Labs**: {', '.join(phase['labs'])}\n")
            f.write(f"- **Mentor Note**: {phase['mentor_note']}\n\n")
    print_success(f"Roadmap exported to {filename}")

def export_to_pdf(roadmap, cert, filename):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(40, 10, f"OffSec Roadmap: {cert}")
    pdf.ln(10)

    for phase in roadmap:
        pdf.set_font("Arial", "B", 12)
        pdf.cell(0, 10, f"Phase {phase['phase']}: {phase['name']}", ln=True)
        pdf.set_font("Arial", "", 10)
        pdf.multi_cell(0, 5, f"Goal: {phase['phase_goal']}")
        pdf.multi_cell(0, 5, f"Skills: {', '.join(phase['skills'])}")
        pdf.multi_cell(0, 5, f"Tools: {', '.join(phase['tools'])}")
        pdf.multi_cell(0, 5, f"Labs: {', '.join(phase['labs'])}")
        pdf.set_font("Arial", "I", 10)
        pdf.multi_cell(0, 5, f"Mentor Note: {phase['mentor_note']}")
        pdf.ln(5)

    pdf.output(filename)
    print_success(f"Roadmap exported to {filename}")
