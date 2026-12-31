"""Showcase demo accounts for trying each portal role."""

DEMO_ACCOUNTS = (
    {
        "role": "Administrator",
        "username": "admin.mwangaza",
        "password": "MwangazaAdmin!26",
    },
    {
        "role": "Teacher",
        "username": "teacher.achieng",
        "password": "MwangazaTeach!26",
    },
    {
        "role": "Student",
        "username": "student.wanjiru",
        "password": "MwangazaLearn!26",
    },
    {
        "role": "Parent",
        "username": "parent.otieno",
        "password": "MwangazaHome!26",
    },
)

DEMO_PASSWORDS = {
    "admin": DEMO_ACCOUNTS[0]["password"],
    "teacher": DEMO_ACCOUNTS[1]["password"],
    "student": DEMO_ACCOUNTS[2]["password"],
    "parent": DEMO_ACCOUNTS[3]["password"],
}
