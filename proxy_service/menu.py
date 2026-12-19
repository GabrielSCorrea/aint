# the options of each role (project description, section 1.2) and the page each one opens
MENU = {
    "administrator": {
        "Schedule Exam": "/exams/create",  # AD_1
        "Exams": "/exams",  # AD_2 and AD_3, with the links of each exam
        "Assign Professors": "/assignments/create",  # AD_4
        "Upload Scans": "/scans/upload",  # AD_5
        "Dashboard": "/dashboard",  # AD_6
    },
    "invigilator": {
        "Associate Student with Sheet": "/attendances",  # EI_1
    },
    "professor": {
        "Answers to Correct": "/corrections",  # PR_1 and PR_2
        "Corrected Answers": "/corrections/done",  # PR_3
    },
    "student": {
        "Enrolled Exams": "/enrollments",  # ST_1
        "Final Grades": "/grades",  # ST_2
        "Scans and Corrections": "/resolutions",  # ST_3
    },
}
