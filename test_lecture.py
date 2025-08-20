from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

def create_test_pdf():
    """Create a test PDF file for frontend testing"""
    filename = "/app/test_lecture.pdf"
    
    c = canvas.Canvas(filename, pagesize=letter)
    
    # Add content to the PDF
    c.drawString(100, 750, "Test Lecture: Introduction to Machine Learning")
    c.drawString(100, 720, "")
    c.drawString(100, 700, "Chapter 1: What is Machine Learning?")
    c.drawString(100, 680, "Machine learning is a subset of artificial intelligence that enables")
    c.drawString(100, 660, "computers to learn and make decisions from data without being")
    c.drawString(100, 640, "explicitly programmed for every task.")
    c.drawString(100, 620, "")
    c.drawString(100, 600, "Key Concepts:")
    c.drawString(120, 580, "• Supervised Learning: Learning with labeled data")
    c.drawString(120, 560, "• Unsupervised Learning: Finding patterns in unlabeled data")
    c.drawString(120, 540, "• Reinforcement Learning: Learning through trial and error")
    c.drawString(100, 520, "")
    c.drawString(100, 500, "Chapter 2: Applications of Machine Learning")
    c.drawString(100, 480, "Machine learning is used in various fields including:")
    c.drawString(120, 460, "• Healthcare: Medical diagnosis and drug discovery")
    c.drawString(120, 440, "• Finance: Fraud detection and algorithmic trading")
    c.drawString(120, 420, "• Technology: Recommendation systems and search engines")
    c.drawString(120, 400, "• Transportation: Autonomous vehicles and route optimization")
    
    c.save()
    print(f"Created test PDF: {filename}")

if __name__ == "__main__":
    create_test_pdf()