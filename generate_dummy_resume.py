from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def create_resume(filename):
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    # Title
    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, height - 50, "Jane Doe")
    
    c.setFont("Helvetica", 12)
    c.drawString(50, height - 70, "jane.doe@example.com | (555) 123-4567 | github.com/janedoe")
    
    # Skills
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, height - 110, "Skills")
    
    c.setFont("Helvetica", 12)
    c.drawString(50, height - 130, "Languages: Python, JavaScript, Java, C++")
    c.drawString(50, height - 150, "Frameworks: Flask, React, Node.js, FastAPI")
    c.drawString(50, height - 170, "Tools: Docker, Kubernetes, AWS, Git, SQL")
    c.drawString(50, height - 190, "Concepts: Machine Learning, REST API, Agile")
    
    # Experience
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, height - 230, "Experience")
    
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, height - 250, "Senior Software Engineer - TechCorp Inc. (2020 - Present)")
    c.setFont("Helvetica", 12)
    c.drawString(70, height - 270, "- Developed scalable backend microservices using Python and FastAPI.")
    c.drawString(70, height - 290, "- Implemented CI/CD pipelines with Docker and GitHub Actions.")
    c.drawString(70, height - 310, "- Built predictive ML models using scikit-learn and pandas.")
    
    c.save()

if __name__ == "__main__":
    create_resume("dummy_resume.pdf")
    print("Created dummy_resume.pdf")
