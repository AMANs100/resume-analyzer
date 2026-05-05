from core.parser import extract_skills

def score_resume(parsed_resume_data, job_description):
    """
    Cross-references applicant resume data against a job description
    for precise skill matching and scoring.
    """
    resume_skills = set(parsed_resume_data.get('skills', []))
    
    # Extract skills from Job Description using the same logic
    jd_skills = set(extract_skills(job_description))
    
    if not jd_skills:
        # If no recognizable skills found in JD, fallback to 0 or manual check
        return {
            'match_percentage': 0,
            'matched_skills': [],
            'missing_skills': [],
            'jd_skills_count': 0
        }
        
    matched_skills = resume_skills.intersection(jd_skills)
    missing_skills = jd_skills.difference(resume_skills)
    
    # Calculate percentage based on how many JD skills are present in the resume
    score = (len(matched_skills) / len(jd_skills)) * 100
    
    # Additional logic: maybe bump score if resume has MORE skills?
    # Keeping it strict to JD match for now.
    
    return {
        'match_percentage': round(score, 1),
        'matched_skills': list(matched_skills),
        'missing_skills': list(missing_skills),
        'jd_skills_count': len(jd_skills),
        'resume_skills_count': len(resume_skills)
    }
