

from personals import *
import json


###################################################### CONFIGURE YOUR RESUME HERE ######################################################

# Default resume path for uploads  
# Your resume file:
default_resume_path = "modules/resumes/sunil_resume.pdf"      # Your resume stored in the same folder


'''
YOU DON'T HAVE TO EDIT THIS FILE, IF YOU ADDED YOUR DEFAULT RESUME.
This file will auto-generate fields required for headline, name, and user identity.
'''

# Auto-generate your resume headline JSON (used internally by tool)
resume_headline = {
    "first_name": first_name,         # From personals.py
    "middle_name": middle_name,       # From personals.py
    "last_name": last_name,           # From personals.py
    "phone": phone_number,
    "location": current_city if current_city else "Tirupati, Andhra Pradesh, India",
    "headline": linkedin_headline,
    "linkedin": linkedIn,
    "skills": [
        "Python", "Machine Learning", "Data Analysis", "NumPy", "Pandas",
        "Cybersecurity", "Threat Detection"
    ]
}

# Convert to JSON string for other modules if needed
resume_headline_json = json.dumps(resume_headline, indent=4)



############################################################################################################
'''
THANK YOU for using this tool 😊! Wishing you the best in your job hunt 🙌🏻!

Sharing is caring! If you found this tool helpful, please share it with your peers 🥺. 
Your support keeps this project alive.

Gratefully yours 🙏🏻,
Sunil Poli
'''
############################################################################################################
