# the options of each role (project description, section 1.2) and the page each one opens
# the paths starting with /options/ are placeholders for pages that do not exist yet
MENU = {
    "administrator": {
        "Schedule Exam": "/exams/create",  # AD_1
        "Enroll Students": "/exams",  # AD_2
        "Order Printing": "/exams",  # AD_3
        "Assign Professors": "/assignments/create",  # AD_4
        "Upload Scans": "/scans/upload",  # AD_5
        "Dashboard": "/options/dashboard",  # AD_6
    },
    "invigilator": {
        "Associate Student with Sheet": "/options/associate-sheet",  # EI_1
    },
    "professor": {
        "Assigned Resolutions": "/corrections",  # PR_1
        "Correct Answers": "/corrections",  # PR_2
        "Corrected Answers": "/corrections/done",  # PR_3
    },
    "student": {
        "Enrolled Exams": "/enrollments",  # ST_1
        "Final Grades": "/options/final-grades",  # ST_2
        "Scans and Corrections": "/options/scans-and-corrections",  # ST_3
    },
}
