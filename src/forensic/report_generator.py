from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Image,
    Table,
    TableStyle
)

from reportlab.lib import colors
from reportlab.lib.styles import (
    getSampleStyleSheet
)

from reportlab.lib.pagesizes import letter

import os


def generate_forensic_report(
    report_path,

    input_image,
    ela_image,

    tamper_image,

    histogram_image,

    final_score,
    classification,

    suspicious_regions,

    ela_score,
    histogram_score,

    blur_score,
    noise_score,
    edge_score,

    copy_move_results,

    exif_results
):

    doc = SimpleDocTemplate(
        report_path,
        pagesize=letter
    )

    styles = getSampleStyleSheet()

    elements = []

    # =========================================
    # TITLE
    # =========================================

    title = Paragraph(
        "Digital Image Forensic Report",
        styles["Title"]
    )

    elements.append(title)

    elements.append(Spacer(1, 20))

    # =========================================
    # EXECUTIVE SUMMARY
    # =========================================

    summary = f"""
    <b>Classification:</b> {classification}<br/><br/>

    <b>Final Forensic Score:</b> {final_score}<br/><br/>

    <b>Suspicious Regions Detected:</b>
    {suspicious_regions}<br/><br/>
    """

    elements.append(
        Paragraph(
            summary,
            styles["BodyText"]
        )
    )

    elements.append(Spacer(1, 20))

    # =========================================
    # KEY FINDINGS
    # =========================================

    findings = []

    if suspicious_regions >= 5:

        findings.append(
            "Localized forensic anomalies detected."
        )

    if (
        copy_move_results["match_count"] > 20
    ):

        findings.append(
            "Potential copy-move similarity regions identified."
        )

    if len(
        exif_results["metadata_flags"]
    ) > 0:

        findings.append(
            "Metadata inconsistencies observed."
        )

    if len(findings) == 0:

        findings.append(
            "No major forensic inconsistencies detected."
        )

    elements.append(
        Paragraph(
            "<b>Key Findings</b>",
            styles["Heading2"]
        )
    )

    for item in findings:

        elements.append(
            Paragraph(
                f"• {item}",
                styles["BodyText"]
            )
        )

    elements.append(Spacer(1, 20))

    # =========================================
    # IMAGE DESCRIPTION
    # =========================================

    elements.append(
    Paragraph(
        "Image Examination Summary",
        styles["Heading2"]
    )
    )

    description = f"""
This image underwent rule-based forensic
evaluation using Error Level Analysis (ELA),
histogram consistency checking, blur analysis,
noise consistency analysis, edge inspection,
copy-move detection and metadata verification.

Final classification:
<b>{classification}</b>

Detected suspicious regions:
<b>{suspicious_regions}</b>
    """

    elements.append(
    Paragraph(
        description,
        styles["BodyText"]
    )
    )

    elements.append(
    Spacer(1,15)
    )

    # =========================================
    # TAMPERING INTERPRETATION
    # =========================================

    reason_text = []

    if suspicious_regions >= 5:
        reason_text.append(
            "Localized anomaly regions detected."
        )

    if ela_score > 20:
        reason_text.append(
            "ELA intensity indicates compression inconsistency."
        )

    if histogram_score > 10:
        reason_text.append(
            "Histogram distribution deviation observed."
        )

    if copy_move_results["match_count"] > 20:
        reason_text.append(
            "Copy-move similarity patterns found."
        )

    if len(
        exif_results["metadata_flags"]
    ) > 0:
        reason_text.append(
            "Metadata inconsistencies detected."
        )

    if len(reason_text)==0:

        reason_text.append(
            "No strong manipulation evidence found."
        )

    for item in reason_text:

        elements.append(
            Paragraph(
                f"• {item}",
                styles["BodyText"]
            )
        )

    elements.append(
        Spacer(1,20)
    )

    # =========================================
    # 2x2 FORENSIC PANEL
    # =========================================

    elements.append(
        Paragraph(
            "Forensic Visualization Panel",
            styles["Heading2"]
        )
    )

    img1 = Image(
        input_image,
        width=220,
        height=160
    )

    img2 = Image(
        ela_image,
        width=220,
        height=160
    )

    img3 = Image(
        tamper_image,
        width=220,
        height=160
    )

    img4 = Image(
        histogram_image,
        width=220,
        height=160
    )

    panel = Table(

    [
    [
    img1,
    img2
    ],

    [
    "Original Image",
    "ELA Image"
    ],

    [
    img3,
    img4
    ],

    [
    "Tampered Regions",
    "Histogram Analysis"
    ]

    ]

    )

    panel.setStyle(

    TableStyle([

    (
    'GRID',
    (0,0),
    (-1,-1),
    1,
    colors.black
    ),

    (
    'ALIGN',
    (0,0),
    (-1,-1),
    'CENTER'
    )

    ])

    )

    elements.append(
        panel
    )

    elements.append(
        Spacer(1,20)
    )

    elements.append(
        Paragraph(
        "Classification Trigger",
        styles["Heading2"]
        )
    )

    trigger_text=[]

    if ela_score>20:
        trigger_text.append(
        "High ELA anomaly score"
    )

    if suspicious_regions>=5:
        trigger_text.append(
        "Localized suspicious regions"
    )

    if histogram_score>10:
        trigger_text.append(
        "Histogram inconsistency"
    )

    if copy_move_results[
    "match_count"
    ]>20:

        trigger_text.append(
        "Copy-move evidence"
    )

    if len(
    exif_results[
    "metadata_flags"
    ]
    )>0:

        trigger_text.append(
        "Metadata anomalies"
    )

    if len(trigger_text)==0:

        trigger_text.append(
        "No strong trigger detected"
        )

    for t in trigger_text:

        elements.append(
        Paragraph(
        f"• {t}",
        styles["BodyText"]
        )
    )

    module_data = [

    ["Metric","Value"],

    [
    "ELA Score",
    str(ela_score)
    ],

    [
    "Histogram Score",
    str(histogram_score)
    ],

    [
    "Blur Score",
    str(blur_score)
    ],

    [
    "Noise Score",
    str(noise_score)
    ],

    [
    "Edge Score",
    str(edge_score)
    ],

    [
    "Copy-Move Matches",
    str(
    copy_move_results[
    "match_count"
    ]
    )
    ],

    [
    "Metadata Flags",
    str(
    len(
    exif_results[
    "metadata_flags"
    ]
    )
    )
    ],

    [
    "Suspicious Regions",
    str(
    suspicious_regions
    )
    ]
    ]

    module_table = Table(
        module_data,
        colWidths=[220, 220]
    )

    module_table.setStyle(TableStyle([

        (
            'BACKGROUND',
            (0, 0),
            (-1, 0),
            colors.gray
        ),

        (
            'TEXTCOLOR',
            (0, 0),
            (-1, 0),
            colors.white
        ),

        (
            'GRID',
            (0, 0),
            (-1, -1),
            1,
            colors.black
        ),

        (
            'FONTNAME',
            (0, 0),
            (-1, 0),
            'Helvetica-Bold'
        )
    ]))

    elements.append(
    Paragraph(
    "Forensic Metrics",
    styles["Heading2"]
    )
    )

    elements.append(
    Spacer(1,10)
    )
    elements.append(module_table)

    elements.append(Spacer(1, 30))

    # =========================================
    # TECHNICAL NOTE
    # =========================================

    note = """
    This report was generated using a rule-based
    digital image forensic framework utilizing
    Error Level Analysis (ELA), copy-move analysis,
    metadata inspection, edge analysis, noise
    analysis, and histogram consistency analysis.

    This system performs heuristic forensic analysis
    and should not be considered legally conclusive
    evidence of image tampering.
    """

    elements.append(
        Paragraph(
            note,
            styles["BodyText"]
        )
    )

    doc.build(elements)