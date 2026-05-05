import re
import PyPDF2
try:
    import spacy
    from spacy.cli import download as spacy_download
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False
    print("Warning: spaCy is not installed. NLP features will be disabled. Falling back to regex.")

# Ensure spaCy model is downloaded if available
MODEL_NAME = "en_core_web_sm"
if SPACY_AVAILABLE:
    try:
        nlp = spacy.load(MODEL_NAME)
    except OSError:
        print(f"Downloading {MODEL_NAME} model for spaCy...")
        try:
            spacy_download(MODEL_NAME)
            nlp = spacy.load(MODEL_NAME)
        except Exception as e:
            print(f"Failed to download spaCy model: {e}")
            SPACY_AVAILABLE = False
else:
    nlp = None

# Common IT and general skills for basic matching (could be expanded significantly)
SKILLS_DB = {
    'python', 'java', 'c++', 'javascript', 'html', 'css', 'react', 'angular', 'vue',
    'node.js', 'express', 'flask', 'django', 'fastapi', 'spring', 'sql', 'mysql',
    'postgresql', 'mongodb', 'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'git',
    'linux', 'bash', 'machine learning', 'nlp', 'deep learning', 'data science',
    'pandas', 'numpy', 'scikit-learn', 'tensorflow', 'pytorch', 'agile', 'scrum',
    'regex', 'rest', 'api', 'graphql', 'c#', '.net', 'php', 'ruby', 'go', 'rust',
    'swift', 'kotlin', 'android', 'ios', 'figma', 'ui/ux', 'devops', 'ci/cd'
}

def extract_text_from_pdf(filepath):
    """Extract all text from a given PDF file."""
    text = ""
    with open(filepath, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
    return text

def extract_email(text):
    """Extract email addresses using regex."""
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    emails = re.findall(email_pattern, text)
    return emails[0] if emails else None

def extract_phone(text):
    """Extract phone numbers using regex."""
    # Matches various phone number formats including international, with/without dashes, etc.
    phone_pattern = r'(\+?\d{1,3}[-.\s]??\(?\d{1,4}\)?[-.\s]??\d{1,4}[-.\s]??\d{1,4}[-.\s]??\d{1,9})'
    phones = re.findall(phone_pattern, text)
    
    # Simple heuristic to get the most likely phone number
    for p in phones:
        # Check if it has at least 10 digits
        digits = re.sub(r'\D', '', p)
        if 10 <= len(digits) <= 15:
            return p.strip()
    return None

def extract_skills(text):
    """Extract skills from text using a hybrid NLP and Keyword matching approach."""
    extracted_skills = set()
    
    # Convert text to lower for easier matching
    text_lower = text.lower()
    
    # 1. Regex/Keyword matching from predefined DB
    for skill in SKILLS_DB:
        # Word boundary matching
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            extracted_skills.add(skill)
            
    return list(extracted_skills)

def extract_name(text):
    """Extract the first prominent Person name."""
    if SPACY_AVAILABLE and nlp:
        doc = nlp(text)
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                # Some validation to ensure it looks like a name
                if len(ent.text.split()) >= 1 and '\n' not in ent.text:
                    return ent.text.strip()
                    
    # Fallback if spaCy is not available
    # Look for capitalized words at the beginning
    lines = text.strip().split('\n')
    for line in lines[:5]: # Look in first 5 lines
        words = line.strip().split()
        if 1 <= len(words) <= 4 and all(w.istitle() for w in words):
            return line.strip()
    return "Unknown"

def parse_resume(filepath):
    """Main function to parse the resume PDF and return structured data."""
    text = extract_text_from_pdf(filepath)
    
    # Clean text slightly (remove multiple newlines/spaces)
    clean_text = re.sub(r'\s+', ' ', text).strip()
    
    data = {
        'name': extract_name(text), # Try with slightly uncleaned text to keep formatting cues sometimes
        'email': extract_email(clean_text),
        'phone': extract_phone(clean_text),
        'skills': extract_skills(clean_text),
        'raw_text_length': len(clean_text)
    }
    
    return data
