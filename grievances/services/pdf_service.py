import io
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether
)
from reportlab.pdfgen import canvas


class NumberedCanvas(canvas.Canvas):
    """
    Two-pass canvas to dynamically compute and draw total page numbers
    and running headers/footers on each page.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_number(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))

        # Header (on page 2 and later)
        if self._pageNumber > 1:
            self.drawString(36, 11 * inch - 25, "Grievance AI — Civic Grievance Portal | Official Report")
            grievance_no = getattr(self, "_grievance_no", "")
            if grievance_no:
                self.drawRightString(8.5 * inch - 36, 11 * inch - 25, f"Tracking No: {grievance_no}")
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.5)
            self.line(36, 11 * inch - 28, 8.5 * inch - 36, 11 * inch - 28)

        # Footer (on all pages)
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(36, 36, 8.5 * inch - 36, 36)

        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.drawString(36, 24, f"Generated on: {now_str} | Confidential Government Record")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(8.5 * inch - 36, 24, page_str)

        self.restoreState()


def generate_grievance_pdf(grievance):
    """
    Generates a PDF report for a given Grievance instance and returns bytes.
    """
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=40,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    # Custom typography styles
    primary_color = colors.HexColor("#0F172A")
    secondary_color = colors.HexColor("#1E3A8A")
    accent_color = colors.HexColor("#0284C7")
    dark_gray = colors.HexColor("#334155")
    light_bg = colors.HexColor("#F8FAFC")
    amber_bg = colors.HexColor("#FFFBEB")
    amber_border = colors.HexColor("#F59E0B")
    amber_text = colors.HexColor("#92400E")

    style_title = ParagraphStyle(
        "DocTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        textColor=primary_color
    )

    style_subtitle = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=13,
        textColor=accent_color
    )

    style_section_heading = ParagraphStyle(
        "SectionHeading",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=15,
        textColor=secondary_color,
        spaceBefore=10,
        spaceAfter=6
    )

    style_body = ParagraphStyle(
        "BodyTextCustom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=dark_gray
    )

    style_body_bold = ParagraphStyle(
        "BodyTextBold",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=13,
        textColor=primary_color
    )

    style_ai_disclaimer = ParagraphStyle(
        "AIDisclaimer",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=13,
        textColor=amber_text
    )

    story = []

    public_no = grievance.grievance_number or f"GRV-{grievance.id:06d}"

    # Header block
    header_table_data = [
        [
            Paragraph("<b>CIVIC GRIEVANCE PORTAL</b><br/><font size=8 color='#64748B'>AI-POWERED GOVERNANCE & RESOLUTION SYSTEM</font>", style_subtitle),
            Paragraph(f"<b>GRIEVANCE REPORT</b><br/><font size=11 color='#0284C7'><b>{public_no}</b></font>", ParagraphStyle("RAlign", parent=style_title, fontSize=16, leading=19, alignment=2))
        ]
    ]

    header_table = Table(header_table_data, colWidths=[3.5 * inch, 3.9 * inch])
    header_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
    ]))

    story.append(header_table)
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=1.5, color=secondary_color, spaceBefore=2, spaceAfter=10))

    # 1. Grievance Overview Table
    location_obj = getattr(grievance, "location", None)
    address_str = location_obj.address if (location_obj and location_obj.address) else "Not Specified"
    coords_str = f"{location_obj.latitude}, {location_obj.longitude}" if (location_obj and location_obj.latitude and location_obj.longitude) else "N/A"

    citizen_name = grievance.citizen.get_full_name() or grievance.citizen.username
    citizen_email = grievance.citizen.email or "N/A"
    created_str = grievance.created_at.strftime("%d %B %Y • %I:%M %p") if grievance.created_at else "N/A"

    overview_data = [
        [
            Paragraph("<b>Grievance ID:</b>", style_body_bold), Paragraph(public_no, style_body),
            Paragraph("<b>Current Status:</b>", style_body_bold), Paragraph(f"<b>{grievance.status}</b>", style_body)
        ],
        [
            Paragraph("<b>Submitted On:</b>", style_body_bold), Paragraph(created_str, style_body),
            Paragraph("<b>Priority:</b>", style_body_bold), Paragraph(grievance.priority, style_body)
        ],
        [
            Paragraph("<b>Submitted By:</b>", style_body_bold), Paragraph(f"{citizen_name} ({citizen_email})", style_body),
            Paragraph("<b>Location:</b>", style_body_bold), Paragraph(address_str, style_body)
        ],
        [
            Paragraph("<b>Coordinates:</b>", style_body_bold), Paragraph(coords_str, style_body),
            Paragraph("<b>Last Updated:</b>", style_body_bold), Paragraph(grievance.updated_at.strftime("%d %b %Y • %I:%M %p") if grievance.updated_at else "N/A", style_body)
        ]
    ]

    overview_table = Table(overview_data, colWidths=[1.3 * inch, 2.4 * inch, 1.2 * inch, 2.5 * inch])
    overview_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), light_bg),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ("PADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))

    story.append(overview_table)
    story.append(Spacer(1, 10))

    # Original Complaint Box
    story.append(Paragraph("Original Grievance Details", style_section_heading))
    complaint_box_data = [
        [Paragraph(f"<b>Title:</b> {grievance.title}", style_body_bold)],
        [Paragraph(f"<b>Description:</b><br/>{grievance.description}", style_body)]
    ]
    complaint_table = Table(complaint_box_data, colWidths=[7.4 * inch])
    complaint_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FFFFFF")),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("PADDING", (0, 0), (-1, -1), 6),
        ("LINEBELOW", (0, 0), (0, 0), 0.5, colors.HexColor("#E2E8F0")),
    ]))
    story.append(complaint_table)
    story.append(Spacer(1, 10))

    # 2. Attachments Section
    attachments = grievance.attachments.all()
    if attachments.exists():
        story.append(Paragraph("Uploaded Attachments & Files", style_section_heading))
        att_data = [[Paragraph("<b>File Name</b>", style_body_bold), Paragraph("<b>Uploaded At</b>", style_body_bold), Paragraph("<b>File Type</b>", style_body_bold)]]
        for att in attachments:
            fname = att.file.name.split("/")[-1] if att.file else "Attachment"
            ftype = fname.split(".")[-1].upper() if "." in fname else "FILE"
            fdate = att.uploaded_at.strftime("%Y-%m-%d %H:%M") if att.uploaded_at else "N/A"
            att_data.append([Paragraph(fname, style_body), Paragraph(fdate, style_body), Paragraph(ftype, style_body)])

        att_table = Table(att_data, colWidths=[4.2 * inch, 2.0 * inch, 1.2 * inch])
        att_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
            ("PADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(att_table)
        story.append(Spacer(1, 10))

    # 3. AI Decision Support & Duplicate Analysis Section
    ai_analysis = getattr(grievance, "ai_analysis", None)
    if ai_analysis:
        ai_elements = []
        ai_elements.append(Paragraph("AI Decision Support — Recommendation Only", style_section_heading))

        # Disclaimer Box
        disclaimer_text = (
            "<b>Notice:</b> The section below provides automated analytical recommendations derived from machine learning models "
            "to assist public officers. These insights represent preliminary suggestions and are NOT final government decisions."
        )
        disc_table = Table([[Paragraph(disclaimer_text, style_ai_disclaimer)]], colWidths=[7.4 * inch])
        disc_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), amber_bg),
            ("BOX", (0, 0), (-1, -1), 1, amber_border),
            ("PADDING", (0, 0), (-1, -1), 6),
        ]))
        ai_elements.append(disc_table)
        ai_elements.append(Spacer(1, 6))

        dept_name = ai_analysis.department.name if ai_analysis.department else "Unspecified"
        conf_score = f"{ai_analysis.confidence * 100:.1f}%" if ai_analysis.confidence is not None else "N/A"
        keywords_str = ", ".join(ai_analysis.keywords) if isinstance(ai_analysis.keywords, list) and ai_analysis.keywords else "None"

        ai_grid = [
            [
                Paragraph("<b>AI Issue Title:</b>", style_body_bold), Paragraph(ai_analysis.issue_title or "N/A", style_body),
                Paragraph("<b>Rec. Department:</b>", style_body_bold), Paragraph(f"{dept_name} (Conf: {conf_score})", style_body)
            ],
            [
                Paragraph("<b>AI Core Issue:</b>", style_body_bold), Paragraph(ai_analysis.core_issue or "N/A", style_body),
                Paragraph("<b>Rec. Priority:</b>", style_body_bold), Paragraph(ai_analysis.priority or "N/A", style_body)
            ],
            [
                Paragraph("<b>AI Summary:</b>", style_body_bold), Paragraph(ai_analysis.summary or "N/A", style_body),
                Paragraph("<b>Keywords:</b>", style_body_bold), Paragraph(keywords_str, style_body)
            ]
        ]

        ai_table = Table(ai_grid, colWidths=[1.3 * inch, 2.4 * inch, 1.2 * inch, 2.5 * inch])
        ai_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), light_bg),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
            ("PADDING", (0, 0), (-1, -1), 5),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        ai_elements.append(ai_table)

        # Related Complaints / Duplicates
        related_qs = grievance.related_complaints.all()
        if related_qs.exists():
            ai_elements.append(Spacer(1, 6))
            ai_elements.append(Paragraph("<b>Duplicate / Related Analysis:</b>", style_body_bold))
            rel_data = [[Paragraph("<b>Related Grievance ID</b>", style_body_bold), Paragraph("<b>Title</b>", style_body_bold), Paragraph("<b>Similarity Score</b>", style_body_bold), Paragraph("<b>Status</b>", style_body_bold)]]
            for rel in related_qs:
                score_pct = f"{rel.similarity_score * 100:.1f}%" if rel.similarity_score is not None else "N/A"
                dup_str = "Confirmed Duplicate" if rel.is_duplicate else "Related Issue"
                rel_no = rel.related_grievance.grievance_number or f"GRV-{rel.related_grievance.id:06d}"
                rel_data.append([
                    Paragraph(rel_no, style_body),
                    Paragraph(rel.related_grievance.title, style_body),
                    Paragraph(score_pct, style_body),
                    Paragraph(dup_str, style_body)
                ])

            rel_table = Table(rel_data, colWidths=[1.6 * inch, 3.4 * inch, 1.2 * inch, 1.2 * inch])
            rel_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
                ("PADDING", (0, 0), (-1, -1), 4),
            ]))
            ai_elements.append(rel_table)

        story.append(KeepTogether(ai_elements))
        story.append(Spacer(1, 10))

    # 4. Officer Decision & Assignment Information
    officer_elements = []
    officer_elements.append(Paragraph("Officer Decision & Assignment Record", style_section_heading))

    latest_assignment = grievance.assignments.order_by("-assigned_at").first()
    assigned_dept = latest_assignment.department.name if (latest_assignment and latest_assignment.department) else "Unassigned"
    assigned_officer = latest_assignment.officer.get_full_name() or latest_assignment.officer.username if (latest_assignment and latest_assignment.officer) else "Unassigned"
    assigned_date = latest_assignment.assigned_at.strftime("%d %b %Y • %I:%M %p") if latest_assignment else "N/A"

    # Officer decision logic status
    if ai_analysis and ai_analysis.department:
        if assigned_dept == ai_analysis.department.name:
            decision_status = "ACCEPTED (Aligned with AI Recommendation)"
        else:
            decision_status = "MODIFIED (Reassigned by Authorized Officer)"
    elif latest_assignment:
        decision_status = "ACCEPTED (Assigned to Officer)"
    else:
        decision_status = "UNDER REVIEW (Pending Officer Action)"

    resolution_obj = getattr(grievance, "resolution", None)
    officer_remarks = resolution_obj.description if resolution_obj else "Officer review in progress."

    off_grid = [
        [
            Paragraph("<b>Officer Decision:</b>", style_body_bold), Paragraph(f"<b>{decision_status}</b>", style_body),
            Paragraph("<b>Assigned Officer:</b>", style_body_bold), Paragraph(assigned_officer, style_body)
        ],
        [
            Paragraph("<b>Final Department:</b>", style_body_bold), Paragraph(assigned_dept, style_body),
            Paragraph("<b>Assigned Date:</b>", style_body_bold), Paragraph(assigned_date, style_body)
        ],
        [
            Paragraph("<b>Final Priority:</b>", style_body_bold), Paragraph(grievance.priority, style_body),
            Paragraph("<b>Officer Remarks:</b>", style_body_bold), Paragraph(officer_remarks, style_body)
        ]
    ]

    off_table = Table(off_grid, colWidths=[1.3 * inch, 2.4 * inch, 1.2 * inch, 2.5 * inch])
    off_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F0FDF4")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#BBF7D0")),
        ("PADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    officer_elements.append(off_table)
    story.append(KeepTogether(officer_elements))
    story.append(Spacer(1, 10))

    # 5. Status History Timeline
    from grievances.serializers import build_grievance_timeline
    timeline_events = build_grievance_timeline(grievance, is_public=False)

    history_elements = []
    history_elements.append(Paragraph("Status History & Chronological Lifecycle Timeline", style_section_heading))

    history_data = [[
        Paragraph("<b>Date & Time</b>", style_body_bold),
        Paragraph("<b>Event Type / Status</b>", style_body_bold),
        Paragraph("<b>Actor & Role</b>", style_body_bold),
        Paragraph("<b>Details / Remarks</b>", style_body_bold)
    ]]

    for ev in timeline_events:
        dt_str = f"{ev.get('date', '')} {ev.get('time', '')}".strip()
        history_data.append([
            Paragraph(dt_str, style_body),
            Paragraph(f"<b>{ev.get('label', '')}</b>", style_body),
            Paragraph(f"{ev.get('actor', '')} ({ev.get('role', '')})", style_body),
            Paragraph(ev.get('remark', '') or "—", style_body)
        ])

    hist_table = Table(history_data, colWidths=[1.8 * inch, 1.8 * inch, 1.8 * inch, 2.0 * inch])
    hist_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    history_elements.append(hist_table)
    story.append(KeepTogether(history_elements))
    story.append(Spacer(1, 10))

    # 6. Resolution Details (if resolved)
    if resolution_obj:
        res_elements = []
        res_elements.append(Paragraph("Grievance Resolution Summary", style_section_heading))
        resolver_name = resolution_obj.resolved_by.get_full_name() or resolution_obj.resolved_by.username if resolution_obj.resolved_by else "Officer"
        res_date = resolution_obj.resolved_at.strftime("%B %d, %Y - %H:%M") if resolution_obj.resolved_at else "N/A"
        
        # Get all resolution evidence files
        res_evidences = list(grievance.evidences.filter(evidence_type="RESOLUTION"))
        evidence_count_str = f"{len(res_evidences)} photograph(s) attached" if res_evidences else ("1 File Attached" if resolution_obj.evidence else "No Attachment Provided")

        res_grid = [
            [
                Paragraph("<b>Resolving Officer:</b>", style_body_bold), Paragraph(resolver_name, style_body),
                Paragraph("<b>Resolution Date:</b>", style_body_bold), Paragraph(res_date, style_body)
            ],
            [
                Paragraph("<b>Resolution Details:</b>", style_body_bold), Paragraph(resolution_obj.description, style_body),
                Paragraph("<b>Resolution Evidence:</b>", style_body_bold), Paragraph(evidence_count_str, style_body)
            ]
        ]
        res_table = Table(res_grid, colWidths=[1.3 * inch, 2.4 * inch, 1.2 * inch, 2.5 * inch])
        res_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("PADDING", (0, 0), (-1, -1), 5),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        res_elements.append(res_table)

        # Embed actual after-repair photographs into the PDF document
        import os
        from reportlab.platypus import Image as RLImage
        
        images_to_embed = []
        for ev in res_evidences:
            if ev.file and hasattr(ev.file, "path") and os.path.exists(ev.file.path):
                images_to_embed.append(ev.file.path)
        
        if not images_to_embed and resolution_obj.evidence and hasattr(resolution_obj.evidence, "path") and os.path.exists(resolution_obj.evidence.path):
            images_to_embed.append(resolution_obj.evidence.path)

        for img_path in images_to_embed:
            try:
                res_elements.append(Spacer(1, 8))
                res_elements.append(Paragraph("<b>After-Repair Photograph (Evidence Uploaded by Department):</b>", style_body_bold))
                res_elements.append(Spacer(1, 4))
                img_flowable = RLImage(img_path, width=4.5 * inch, height=2.8 * inch)
                img_flowable.hAlign = 'CENTER'
                res_elements.append(img_flowable)
            except Exception as img_err:
                pass

        story.append(KeepTogether(res_elements))
        story.append(Spacer(1, 10))


    # 7. Citizen Feedback (if present)
    feedback_obj = getattr(grievance, "feedback", None)
    if feedback_obj:
        fb_elements = []
        fb_elements.append(Paragraph("Citizen Feedback & Verification", style_section_heading))
        stars = "★" * feedback_obj.rating + "☆" * (5 - feedback_obj.rating)
        fb_date = feedback_obj.created_at.strftime("%Y-%m-%d %H:%M") if feedback_obj.created_at else "N/A"
        satisfactory = "Yes" if feedback_obj.rating >= 3 else "No"

        fb_grid = [
            [
                Paragraph("<b>Rating:</b>", style_body_bold), Paragraph(f"<font color='#D97706'><b>{stars} ({feedback_obj.rating}/5)</b></font>", style_body),
                Paragraph("<b>Resolved Satisfactorily?</b>", style_body_bold), Paragraph(satisfactory, style_body)
            ],
            [
                Paragraph("<b>Comments:</b>", style_body_bold), Paragraph(feedback_obj.comment or "No comment left.", style_body),
                Paragraph("<b>Feedback Date:</b>", style_body_bold), Paragraph(fb_date, style_body)
            ]
        ]
        fb_table = Table(fb_grid, colWidths=[1.3 * inch, 2.4 * inch, 1.2 * inch, 2.5 * inch])
        fb_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FEFCE8")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#FEF08A")),
            ("PADDING", (0, 0), (-1, -1), 5),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        fb_elements.append(fb_table)
        story.append(KeepTogether(fb_elements))
        story.append(Spacer(1, 10))

    # Build PDF with custom NumberedCanvas
    doc._grievance_no = public_no
    doc.build(story, canvasmaker=NumberedCanvas)

    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
